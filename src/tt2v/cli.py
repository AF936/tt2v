"""命令行入口:``tt2v generate`` / ``tt2v inspect``。"""

from __future__ import annotations

import argparse
import sys
from typing import Dict, List, Optional

from . import __version__
from .core import (
    DEFAULT_MODULE,
    TableError,
    analyse,
    generate,
    load_table,
    write_sources,
)


def _parse_resets(items: Optional[List[str]]) -> Dict[str, int]:
    """把 ``R_NS=1`` 之类的参数解析成字典。"""
    out: Dict[str, int] = {}
    for item in items or []:
        name, sep, value = item.partition("=")
        if not sep or value not in {"0", "1"}:
            raise SystemExit(f"--reset 需要 name=0 或 name=1,收到:{item!r}")
        out[name.strip()] = int(value)
    return out


def _cmd_inspect(args: argparse.Namespace) -> int:
    model = analyse(load_table(args.csv))
    print(f"状态位 ({model.n_bits} bit):{', '.join(model.input_columns)}")
    print("D 列映射:")
    for idx in sorted(model.d_columns):
        print(f"  D{idx} <- {model.d_columns[idx]}  :  {model.d_equations[idx]}")
    if model.output_columns:
        print("输出方程:")
        for name in model.output_columns:
            print(f"  {name} = {model.output_equations[name]}")
    else:
        print("未检测到输出列")
    return 0


def _cmd_generate(args: argparse.Namespace) -> int:
    model = analyse(load_table(args.csv))
    module, testbench = generate(
        model,
        module_name=args.module,
        clk=args.clk,
        rst=args.rst,
        reset_values=_parse_resets(args.reset),
    )

    if args.stdout:
        print(module)
        return 0

    module_path, tb_path = write_sources(module, testbench, args.out, args.module)
    print(f"状态位 {model.n_bits} bit,输出 {len(model.output_columns)} 个")
    print(f"模块    : {module_path}")
    print(f"测试台  : {tb_path}")
    if not model.output_columns:
        print("提示:未检测到输出列,生成的模块只有状态寄存器")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tt2v",
        description="从 CSV 真值表生成可综合的 Verilog 有限状态机(未化简 SOP)",
    )
    parser.add_argument("--version", action="version", version=f"tt2v {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_gen = sub.add_parser("generate", help="生成 Verilog 模块与测试台")
    p_gen.add_argument("csv", help="真值表 CSV 路径")
    p_gen.add_argument("-o", "--out", default=".", help="输出目录(默认当前目录)")
    p_gen.add_argument("-m", "--module", default=DEFAULT_MODULE, help="模块名")
    p_gen.add_argument("--clk", default="clk", help="时钟端口名")
    p_gen.add_argument("--rst", default="rst_n", help="复位端口名")
    p_gen.add_argument(
        "--reset", action="append", metavar="NAME=0|1",
        help="指定某输出在复位时的电平,可重复,例如 --reset R_NS=1",
    )
    p_gen.add_argument("--stdout", action="store_true", help="只把模块源码打印到标准输出")
    p_gen.set_defaults(func=_cmd_generate)

    p_ins = sub.add_parser("inspect", help="只打印解析出的方程,不生成文件")
    p_ins.add_argument("csv", help="真值表 CSV 路径")
    p_ins.set_defaults(func=_cmd_inspect)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except TableError as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
