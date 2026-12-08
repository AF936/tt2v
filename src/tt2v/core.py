"""公共 API:把 CSV 真值表转换成 Verilog 模块与测试台。

核心逻辑沿用同一套算法:对每个取值列收集最小项,拼成未化简的 SOP,
再注入模块模板。这样生成结果与论文中的实现逐字节一致。
"""

from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import pandas as pd

from ._engine import (
    build_expression_for_output,
    detect_state_columns,
    gen_verilog_testbench,
    gen_verilog_module,
)

DEFAULT_MODULE = "traffic_light_controller"


class TableError(ValueError):
    """真值表结构不合法(缺列、无法推断状态位等)。"""


@dataclass
class FsmModel:
    """一张真值表解析出的状态机模型。"""

    input_columns: List[str]
    d_columns: Dict[int, str]
    output_columns: List[str]
    d_equations: Dict[int, str]
    output_equations: Dict[str, str]

    @property
    def n_bits(self) -> int:
        return len(self.input_columns)


def load_table(path: os.PathLike | str) -> pd.DataFrame:
    """读取 CSV 真值表。

    兼容 UTF-8 BOM、行尾空格、True/False 文本以及末尾空列。
    """
    df = pd.read_csv(path, dtype=str)
    df.columns = [str(c).strip().lstrip("\ufeff") for c in df.columns]
    df = df.loc[:, [c for c in df.columns if c]]
    if df.empty or df.shape[1] == 0:
        raise TableError(f"{path}: 表格为空")
    for col in df.columns:
        df[col] = (
            df[col]
            .replace({"True": "1", "False": "0", "true": "1", "false": "0"})
            .astype(str)
            .str.strip()
        )
    return df


def detect_columns(df: pd.DataFrame) -> Tuple[List[str], Dict[int, str]]:
    """推断状态位列与 D 列。

    返回 ``(input_columns, {d_index: column})``。
    """
    input_cols = detect_state_columns(df)
    if not input_cols:
        rows = len(df)
        if rows == 0:
            raise TableError("表格为空,无法推断状态位")
        k = max(1, int(math.floor(math.log2(rows))))
        input_cols = list(df.columns[:k])

    n_bits = len(input_cols)
    d_cols: Dict[int, str] = {}

    pattern = re.compile(r"^[dD]\[?(\d+)\]?$")
    for col in df.columns:
        m = pattern.match(col.strip())
        if m:
            idx = int(m.group(1))
            if 0 <= idx < n_bits:
                d_cols[idx] = col

    if len(d_cols) != n_bits:
        rest = [c for c in df.columns if c not in set(input_cols)]
        binary = [c for c in rest if set(df[c].dropna().unique()) <= {"0", "1"}]
        if len(binary) >= n_bits:
            for i, col in enumerate(binary[:n_bits]):
                d_cols.setdefault(n_bits - 1 - i, col)

    missing = [i for i in range(n_bits) if i not in d_cols]
    if missing:
        names = ", ".join(f"D{i}" for i in missing)
        raise TableError(f"无法确定 D 列映射,缺少 {names}")
    return input_cols, d_cols


def analyse(df: pd.DataFrame) -> FsmModel:
    """解析真值表,得到驱动方程与输出方程(均为未化简 SOP)。"""
    input_cols, d_cols = detect_columns(df)
    n_bits = len(input_cols)

    d_eqs = {i: build_expression_for_output(df, input_cols, d_cols[i]) for i in range(n_bits)}
    out_cols = [
        c for c in df.columns
        if c not in set(input_cols) and c not in set(d_cols.values())
    ]
    out_eqs = {o: build_expression_for_output(df, input_cols, o) for o in out_cols}
    return FsmModel(input_cols, d_cols, out_cols, d_eqs, out_eqs)


def generate(
    model: FsmModel,
    *,
    module_name: str = DEFAULT_MODULE,
    clk: str = "clk",
    rst: str = "rst_n",
    reset_values: Optional[Mapping[str, int]] = None,
    active_low_reset: bool = True,
) -> Tuple[str, str]:
    """由模型生成 ``(module_source, testbench_source)``。

    ``reset_values`` 指定各输出在复位时的电平,缺省为 0。
    """
    values = dict(reset_values or {})
    out_rst = {name: int(values.get(name, 0)) for name in model.output_columns}

    d_eqs = dict(model.d_equations)
    out_eqs = dict(model.output_equations)
    if model.n_bits == 1:
        d_eqs = {k: v.replace("Q[0]", "Q") for k, v in d_eqs.items()}
        out_eqs = {k: v.replace("Q[0]", "Q") for k, v in out_eqs.items()}

    module = gen_verilog_module(
        module_name, clk, rst, active_low_reset,
        model.n_bits, d_eqs, model.output_columns, out_eqs, out_rst,
    )
    testbench = gen_verilog_testbench(module_name, clk, rst, model.output_columns)
    return module, testbench


def generate_from_csv(
    path: os.PathLike | str, **kwargs
) -> Tuple[str, str]:
    """一步完成:读 CSV → 解析 → 生成源码。"""
    return generate(analyse(load_table(path)), **kwargs)


def write_sources(
    module: str,
    testbench: str,
    outdir: os.PathLike | str,
    module_name: str = DEFAULT_MODULE,
) -> Tuple[str, str]:
    """把源码写盘,返回两个文件路径。"""
    os.makedirs(outdir, exist_ok=True)
    module_path = os.path.join(outdir, f"{module_name}.v")
    tb_path = os.path.join(outdir, f"{module_name}_tb.v")
    with open(module_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(module)
    with open(tb_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(testbench)
    return module_path, tb_path
