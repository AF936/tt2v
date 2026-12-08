"""Command-line interface: ``tt2v generate`` and ``tt2v inspect``."""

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
    """Turn ``R_NS=1`` style arguments into a dict."""
    out: Dict[str, int] = {}
    for item in items or []:
        name, sep, value = item.partition("=")
        if not sep or value not in {"0", "1"}:
            raise SystemExit(f"--reset expects name=0 or name=1, got: {item!r}")
        out[name.strip()] = int(value)
    return out


def _cmd_inspect(args: argparse.Namespace) -> int:
    model = analyse(load_table(args.csv))
    print(f"state bits ({model.n_bits}): {', '.join(model.input_columns)}")
    print("next-state (D) columns:")
    for idx in sorted(model.d_columns):
        print(f"  D{idx} <- {model.d_columns[idx]}  :  {model.d_equations[idx]}")
    if model.output_columns:
        print("output equations:")
        for name in model.output_columns:
            print(f"  {name} = {model.output_equations[name]}")
    else:
        print("no output columns detected")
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
    print(f"{model.n_bits} state bits, {len(model.output_columns)} outputs")
    print(f"module    : {module_path}")
    print(f"testbench : {tb_path}")
    if not model.output_columns:
        print("note: no output columns detected; the module only holds the state register")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tt2v",
        description=(
            "Generate a synthesizable Verilog FSM from a CSV truth table "
            "(unminimized sum-of-products)"
        ),
    )
    parser.add_argument("--version", action="version", version=f"tt2v {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_gen = sub.add_parser("generate", help="emit a Verilog module and testbench")
    p_gen.add_argument("csv", help="path to the truth-table CSV")
    p_gen.add_argument("-o", "--out", default=".", help="output directory (default: current)")
    p_gen.add_argument("-m", "--module", default=DEFAULT_MODULE, help="module name")
    p_gen.add_argument("--clk", default="clk", help="clock port name")
    p_gen.add_argument("--rst", default="rst_n", help="reset port name")
    p_gen.add_argument(
        "--reset", action="append", metavar="NAME=0|1",
        help="reset level for one output; repeatable, e.g. --reset R_NS=1",
    )
    p_gen.add_argument("--stdout", action="store_true", help="print the module instead of writing files")
    p_gen.set_defaults(func=_cmd_generate)

    p_ins = sub.add_parser("inspect", help="print the derived equations without writing files")
    p_ins.add_argument("csv", help="path to the truth-table CSV")
    p_ins.set_defaults(func=_cmd_inspect)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except TableError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
