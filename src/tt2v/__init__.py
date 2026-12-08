"""tt2v — generate synthesizable Verilog FSMs from CSV truth tables."""

from .core import (
    FsmModel,
    TableError,
    analyse,
    detect_columns,
    generate,
    generate_from_csv,
    load_table,
    write_sources,
)

__version__ = "0.1.0"
__all__ = [
    "FsmModel",
    "TableError",
    "analyse",
    "detect_columns",
    "generate",
    "generate_from_csv",
    "load_table",
    "write_sources",
    "__version__",
]
