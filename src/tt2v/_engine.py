#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从目录/文件中的 state_machine.csv 读取真值表，自动生成 D 方程与输出方程（SOP，不化简），并生成 Verilog 模块与测试台。
"""
import os
import sys
import re
import math
import glob
import textwrap

try:
    import pandas as pd
except Exception as e:
    print("需要 pandas 库：pip install pandas")
    raise

# ---------- 辅助：识别状态位和生成 SOP 表达式 ----------
def detect_state_columns(df):
    # 优先匹配 Q0, Q1, Q[0], Q[1] 等
    q_regex = re.compile(r'^(Q\[(\d+)\]|Q(\d+)|q\[(\d+)\]|q(\d+))$')
    matched = []
    for col in df.columns:
        if q_regex.match(col.strip()):
            matched.append(col)
    if matched:
        def keyfn(c):
            m = re.match(r'^Q\[(\d+)\]|^q\[(\d+)\]|^Q(\d+)|^q(\d+)', c)
            if not m:
                return c
            for g in m.groups():
                if g and g.isdigit():
                    return int(g)
            return c
        return sorted(matched, key=keyfn)

    # 尝试根据行数为 2^k 来猜测状态位数
    rows = len(df)
    if rows > 0:
        for candidate in range(min(len(df.columns), int(math.log2(rows)) + 2), -1, -1):
            if candidate > 0 and 2**candidate == rows:
                return list(df.columns[:candidate])

    # 回退：选择最左侧连续的二值列，最多取 floor(log2(rows)) 个
    bin_cols = []
    for col in df.columns:
        vals = set([str(v).strip() for v in df[col].dropna().unique()])
        if vals.issubset({'0','1','True','False','true','false','T','F','t','f'}):
            bin_cols.append(col)
        else:
            break
    if bin_cols:
        max_k = int(math.floor(math.log2(rows))) if rows>0 else len(bin_cols)
        if max_k <= 0:
            max_k = len(bin_cols)
        return bin_cols[:max_k]
    return []

def format_var_name(col):
    # 将列名格式化为 Verilog 中对当前状态位的引用
    m = re.match(r'^[Qq]\[(\d+)\]$', col)
    if m:
        return f'Q[{int(m.group(1))}]'
    m2 = re.match(r'^[Qq](\d+)$', col)
    if m2:
        return f'Q[{int(m2.group(1))}]'
    # 其它名字转换为安全的标识符
    name = re.sub(r'[^0-9A-Za-z_]', '_', col.strip())
    if re.match(r'^\d', name):
        name = '_' + name
    return name

def build_expression_for_output(df, input_cols, out_col):
    # 用 SOP（每行一个与项，所有与项或起来）构造输出表达式
    expr_terms = []
    for idx, row in df.iterrows():
        val = row[out_col]
        if pd.isnull(val):
            continue
        try:
            v_int = int(str(val).strip())
        except:
            if str(val).strip().lower() in ('true','t'):
                v_int = 1
            else:
                continue
        if v_int != 1:
            continue
        term_parts = []
        for col in input_cols:
            var = format_var_name(col)
            cell = row[col]
            try:
                bit = int(str(cell).strip())
            except:
                bit = 1 if str(cell).strip().lower() in ('true','t') else 0
            if bit == 1:
                term_parts.append(var)
            else:
                term_parts.append(f'~{var}')
        if not term_parts:
            term = '1'
        else:
            term = ' & '.join(term_parts)
            if len(term_parts) > 1:
                term = '(' + term + ')'
        expr_terms.append(term)
    if len(expr_terms) == 0:
        return '1\'b0'
    if len(expr_terms) == len(df):
        return '1\'b1'
    return ' | '.join(expr_terms)

# ---------- Verilog 生成部分（几乎保留你提供的代码结构） ----------
def gen_verilog_module(module_name, clk, rst, rst_active_low, n_bits, d_eqs, out_names, out_eqs, out_rst_vals):
    lines = []
    lines.append("`timescale 1ns / 1ps\n")
    ports = [f"input        {clk}", f"input        {rst}"]
    for o in out_names:
        ports.append(f"output reg   {o}")
    lines.append(f"module {module_name} (")
    for i, p in enumerate(ports):
        comma = "," if i != len(ports) - 1 else ""
        lines.append(f"    {p}{comma}")
    lines.append(");\n")
    # Q 寄存器
    if n_bits == 1:
        lines.append(f"reg Q;")
    else:
        lines.append(f"reg [{n_bits - 1}:0] Q;")
    # D 线网声明（按索引声明）
    for idx in range(n_bits - 1, -1, -1):
        lines.append(f"wire D{idx};")
    lines.append("")
    # D 方程
    lines.append("// D flip-flop driver equations")
    for idx in range(n_bits - 1, -1, -1):
        expr = d_eqs.get(idx, "1'b0")
        lines.append(f"assign D{idx} = {expr};")
    lines.append("")
    # 异步复位 always 块
    if rst_active_low:
        lines.append(f"always @(posedge {clk} or negedge {rst}) begin")
        lines.append(f"    if (!{rst}) begin")
    else:
        lines.append(f"always @(posedge {clk} or posedge {rst}) begin")
        lines.append(f"    if ({rst}) begin")
    # 复位赋值
    if n_bits == 1:
        q_reset = "1'b0"
    else:
        q_reset = f"{n_bits}'b" + "0" * n_bits
    lines.append(f"        Q    <= {q_reset};")
    for o in out_names:
        v = out_rst_vals.get(o, 0)
        lines.append(f"        {o} <= 1'b{v};")
    lines.append("    end else begin")
    # 更新 Q
    d_names = [f"D{idx}" for idx in range(n_bits - 1, -1, -1)]
    concat = "{" + ", ".join(d_names) + "}"
    lines.append(f"        Q <= {concat};")
    # 输出更新
    for o in out_names:
        lines.append(f"        {o} <= {out_eqs[o]};")
    lines.append("    end")
    lines.append("end\n")
    lines.append("endmodule")
    return "\n".join(lines)

def gen_verilog_testbench(module_name, clk, rst, outputs):
    wires = "\n".join([f"wire {name};" for name in outputs])
    inst_lines = []
    inst_lines.append(f"{module_name} uut (")
    inst_lines.append(f"    .{clk}    ({clk}),")
    inst_lines.append(f"    .{rst}  ({rst}),")
    for i, name in enumerate(outputs):
        comma = "," if i != len(outputs) - 1 else ""
        inst_lines.append(f"    .{name}   ({name}){comma}")
    inst_lines.append(");")
    inst = "\n".join(inst_lines)

    tb = textwrap.dedent(f"""\
    `timescale 1ns / 1ps

    module {module_name}_tb;
    reg {clk};
    reg {rst};

    {wires}

    {inst}

    // clock generation
    initial begin
        {clk} = 1'b0;
        forever #10 {clk} = ~{clk};  // 10 ns period
    end
    
    initial begin
        $dumpfile("{module_name}.vcd");                // dump file, rename if needed
        $dumpvars(0, {module_name}_tb); // 0 = include all signals recursively
    end
    
    // reset and simulation control
    initial begin
        {rst} = 1'b0;  // start in reset
        #100;          // hold reset for 100 ns
        {rst} = 1'b1;  // release reset
        #1000;         // keep simulating
        $finish;
    end

    endmodule
    """)
    return tb

# ---------- 主流程：读取 CSV、识别列、生成表达式与 Verilog ----------
def find_state_machine_csv(path):
    # 如果 path 是文件，直接使用；如果是目录，则在目录下寻找 state_machine.csv（不区分大小写）
    p = os.path.expanduser(path)
    if os.path.isfile(p):
        return os.path.abspath(p)
    if os.path.isdir(p):
        # 在目录下查找 state_machine.csv、State_Machine.csv 等
        candidates = glob.glob(os.path.join(p, 'state_machine.csv')) + \
                     glob.glob(os.path.join(p, 'State_Machine.csv')) + \
                     glob.glob(os.path.join(p, 'state_machine*.csv'))
        if candidates:
            return os.path.abspath(candidates[0])
    # 如果给的是通配符模式
    matched = glob.glob(p)
    if matched:
        for m in matched:
            if os.path.isfile(m):
                return os.path.abspath(m)
    return None

def ask_choose(prompt, options):
    # 简单交互：列出选项（索引+名称），让用户选择 "y" 或按回车默认 y
    print(prompt)
    for i, name in enumerate(options):
        print(f"  [{i}] {name}")
    ans = input("按 y 确认 (其它任意键跳过)：").strip().lower() or 'y'
    return ans == 'y'

