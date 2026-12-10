# tt2v

[![PyPI](https://img.shields.io/pypi/v/tt2v.svg)](https://pypi.org/project/tt2v/)
[![Python versions](https://img.shields.io/pypi/pyversions/tt2v.svg)](https://pypi.org/project/tt2v/)

**Generate synthesizable Verilog finite-state machines from a CSV truth table.**

You write the state transition table in Excel, export it as CSV, and `tt2v` emits a
complete Verilog module plus a testbench — no Karnaugh maps, no manual Boolean
minimization, no hand-written RTL.

## Quick start

Three states, three lamps, cycling `00 → 01 → 10 → 00`.

`table.csv`:

```csv
Q1,Q0,D1,D0,A,B,C
0,0,0,1,1,0,0
0,1,1,0,0,1,0
1,0,0,0,0,0,1
```

```bash
pip install tt2v
tt2v generate table.csv -o rtl --module seq3
```

```
2 state bits, 3 outputs
module    : rtl/seq3.v
testbench : rtl/seq3_tb.v
```

`tt2v` derives the driver equations from the table and writes them into the module:

```verilog
module seq3 (
    input        clk,
    input        rst_n,
    output reg   A,
    output reg   B,
    output reg   C
);

reg [1:0] Q;
wire D1;
wire D0;

// D flip-flop driver equations
assign D1 = (Q[0] & ~Q[1]);
assign D0 = (~Q[0] & ~Q[1]);

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        Q <= 2'b00;
        A <= 1'b0;
        B <= 1'b0;
        C <= 1'b0;
    end else begin
        Q <= {D1, D0};
        A <= (~Q[0] & ~Q[1]);
        B <= (Q[0] & ~Q[1]);
        C <= (~Q[0] & Q[1]);
    end
end
endmodule
```

## Install

```bash
pip install tt2v
```

Other sources:

```bash
# wheel attached to the latest release
pip install https://github.com/AF936/tt2v/releases/download/v0.1.0/tt2v-0.1.0-py3-none-any.whl

# directly from the repository
pip install git+https://github.com/AF936/tt2v.git

# from a checkout, with test dependencies (development)
pip install -e ".[dev]"
```

Requirements: Python 3.9–3.13 and `pandas>=2.0`.

## CSV format

One row per state, one column per signal. Column **names** decide the role — order does
not matter:

| Column | Role |
|---|---|
| `Q0, Q1, Q2, Q3` (or `Q[0]..`, `q0..`) | current state bits |
| `D0, D1, D2, D3` (or `D[0]..`) | next state bits |
| anything else with `0/1` values | output ports |

```
Q3,Q2,Q1,Q0,D3,D2,D1,D0,R_NS,Y_NS,G_NS,R_EW,Y_EW,G_EW
0,0,0,0,0,0,0,1,1,0,0,0,0,1
0,0,0,1,0,0,1,0,1,0,0,0,0,1
...
```

Rules worth knowing:

- **Values must be `0` or `1`.** `X` / `x` / don't-care cells are *not* supported: they are
  read as `0`, which silently changes the equation. Write explicit `0`.
- **Rows you omit are treated as "all zeros"** — an unlisted state drives every `D` bit to
  `0`, so it jumps to state `0` on the next clock. List every reachable state.
- **Duplicate rows** are allowed but produce duplicate product terms (harmless, only longer).
- **Missing `D` columns**: if no `D*` names are found, the leftmost binary columns are used
  as the next-state columns. If the count still does not match, the tool stops with an
  error instead of guessing.
- **UTF-8 with or without BOM**, trailing empty columns and `True`/`False` text are tolerated.

## What gets generated

`NAME.v` — a synchronous FSM:

- ports `clk`, `rst_n` (rename with `--clk` / `--rst`), then one `output reg` per output column
- `reg [n-1:0] Q;` for the state, plus `wire Dn..D0`
- one `assign Dn = ...;` per state bit, an unminimized sum-of-products
- an asynchronous, **active-low** reset (`negedge rst_n`) that clears `Q` and forces each
  output to its reset level (0 unless given with `--reset`)
- outputs are **registered**: they update in the same clocked block as `Q`, so an output
  reflects the state one clock after that state is entered

`NAME_tb.v` — a plain simulation harness:

- 20 ns clock (`forever #10`), reset held low for 100 ns, then 1000 ns of free running
- `$dumpfile("NAME.vcd")` / `$dumpvars` so a simulator writes a waveform
- no assertions and no expected values: it exercises the design, it does not check it

## CLI

```bash
tt2v generate TABLE.csv [-o DIR] [-m NAME] [--clk CLK] [--rst RST] [--reset NAME=V]... [--stdout]
tt2v inspect  TABLE.csv
```

| Option | Meaning |
|---|---|
| `-o, --out` | output directory (default: current) |
| `-m, --module` | module name, also the file name (default `traffic_light_controller`) |
| `--clk`, `--rst` | clock and reset port names |
| `--reset NAME=V` | reset level of one output, repeatable; unlisted outputs reset to `0` |
| `--stdout` | print the module instead of writing files |

Repeat `--reset` once per output; any output not listed resets to `0`:

```bash
tt2v generate table.csv --reset R_NS=1 --reset R_EW=1
```

`inspect` prints the detected state bits, the `D` column mapping and every derived
equation, without writing anything — useful for checking a table before generating.

Exit codes: `0` success, `2` invalid table (the reason is printed to stderr).

## Python API

```python
from tt2v import analyse, generate, load_table, write_sources

model = analyse(load_table("table.csv"))
print(model.input_columns)          # ['Q0', 'Q1']
print(model.output_equations["A"])  # (~Q[0] & ~Q[1])

module, testbench = generate(model, module_name="seq3", reset_values={"A": 1})
write_sources(module, testbench, "rtl", "seq3")
```

`FsmModel` exposes `input_columns`, `d_columns`, `output_columns`, `d_equations`,
`output_equations` and `n_bits`, so equations can be post-processed before emitting RTL.

## Examples

The repository ships three traffic-light controllers used to validate the tool
(under `examples/` in a git checkout; they are not part of the installed package):

| Example | Intersection | Outputs |
|---|---|---|
| `machine1` | four-way, straight through | 6 |
| `machine2` | T-junction with left turns | 12 |
| `machine3` | complex junction with left-turn pockets | 25 |

```bash
tt2v generate examples/machine1/state_machine.csv -o build \
     --module traffic_light_controller --reset R_NS=1 --reset R_EW=1
```

`expected/` contains the RTL generated for them. From a git checkout, the test suite
regenerates each one and asserts **byte-for-byte equality**, so any change in output is
caught immediately:

```bash
pip install -e ".[dev]"
pytest
```

## Limitations

- **Moore machines only.** Outputs depend on the current state, not on additional inputs.
- **Single-bit outputs.** There are no buses or multi-bit ports.
- **No don't-care (`X`) handling**, see the CSV rules above.
- **No minimization.** Expressions contain one product term per matching row; synthesis
  optimizes them, but long tables produce long lines.
- **No state re-encoding.** State codes are used exactly as written.
- **No testbench checking.** The generated testbench drives clock and reset only; there are
  no assertions, expected values or coverage.
- **No Vivado project generation and no simulation** — `tt2v` writes Verilog, it does not
  run it.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `cannot determine the next-state columns; missing D2` | `D` columns not named `D0..Dn` and the remaining binary columns are too few | rename the columns to `D0..Dn` |
| `table is empty` | CSV has no data rows | check the export |
| Output port missing from the module | the column is named `Q*` or `D*` and was taken as a state/next-state column | rename it (e.g. `out_a`) |
| Equation looks wrong for some rows | those rows use `X` or are missing | write `0`/`1` explicitly, list every state |
| Generated RTL is very wide | expected: expressions are unminimized | let synthesis optimize, or minimize downstream |

## How it works

1. `load_table` reads the CSV and normalizes values (`True`/`False`, whitespace, BOM).
2. `detect_columns` finds state bits by name, falling back to `log2(rows)` columns.
3. For each `D` and output column, `build_expression_for_output` collects the rows where
   the column is `1` and joins the corresponding minterms with `|`, each minterm
   containing every state bit.
4. `gen_verilog_module` injects the expressions into a module template;
   `gen_verilog_testbench` builds a clock/reset testbench that instantiates it.

No minimization, no state re-encoding, no external tools. The generated code is plain
Verilog-2001 and has been simulated with Xilinx Vivado 2024.1 (Artix-7 `xc7a35tcsg324-1`).

## Provenance

The algorithm and the three examples come from the paper *An Implementing Traffic Light
Signal Control Verilog-Based System* (CCNIS 2025, DOI
[10.1109/CCNIS69465.2025.00102](https://doi.org/10.1109/CCNIS69465.2025.00102)).
This package is the cleaned-up, installable form of the original script.

## Changelog

See [CHANGELOG.md](https://github.com/AF936/tt2v/blob/main/CHANGELOG.md).

## License

MIT — see [LICENSE](https://github.com/AF936/tt2v/blob/main/LICENSE).
