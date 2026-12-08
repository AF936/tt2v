"""Byte-for-byte comparison: regenerate the examples and diff against expected/."""

from __future__ import annotations

import pathlib

import pytest

from tt2v import analyse, generate, load_table

ROOT = pathlib.Path(__file__).resolve().parents[1]

CASES = [
    ("machine1", "traffic_light_controller"),
    ("machine2", "traffic_light_controller_2"),
    ("machine3", "traffic_light_controller_3"),
]


def _reset_values(model):
    """Red signals reset to 1, everything else to 0 (matches the original projects)."""
    values = {}
    for name in model.output_columns:
        low = name.lower()
        values[name] = 1 if ("red" in low or name.upper().startswith("R_")) else 0
    return values


@pytest.mark.parametrize("machine,module", CASES)
def test_generate_matches_expected(machine: str, module: str) -> None:
    csv_path = ROOT / "examples" / machine / "state_machine.csv"
    model = analyse(load_table(csv_path))
    src, tb = generate(model, module_name=module, reset_values=_reset_values(model))

    expected_src = (ROOT / "expected" / machine / f"{module}.v").read_bytes()
    expected_tb = (ROOT / "expected" / machine / f"{module}_tb.v").read_bytes()

    # byte-for-byte comparison (newlines are LF)
    assert src.encode("utf-8") == expected_src
    assert tb.encode("utf-8") == expected_tb


def test_detects_state_and_output_columns() -> None:
    model = analyse(load_table(ROOT / "examples" / "machine1" / "state_machine.csv"))
    assert model.n_bits == 4
    assert model.input_columns == ["Q0", "Q1", "Q2", "Q3"]
    assert model.output_columns == ["R_NS", "Y_NS", "G_NS", "R_EW", "Y_EW", "G_EW"]
