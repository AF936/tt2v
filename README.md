# tt2v

**Generate synthesizable Verilog finite-state machines from a CSV truth table.**

You write the state transition table in Excel, export it as CSV, and `tt2v` emits a
complete Verilog module plus a testbench — no Karnaugh maps, no manual Boolean
minimization, no hand-written RTL.

```bash
pip install tt2v
tt2v generate examples/machine1/state_machine.csv -o build --module traffic_light_controller --reset R_NS=1 --reset R_EW=1
```

```verilog
// build/traffic_light_controller.v  (excerpt)
assign D3 = (Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | ...
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        Q    <= 4'b0000;
        R_NS <= 1'b1;   // reset level comes from --reset
        ...
```

## Why

Hand-writing a small FSM is easy; hand-writing a *correct* one with a dozen outputs
and a dozen states is not. `tt2v` turns the part you can get right — the truth table —
into RTL, so the repetitive part is done by a script:

- state bits are detected automatically (`Q0..Qn`, `Q[0]..Q[n]`)
- next-state columns are matched to `D0..Dn`
- every remaining binary column becomes an output port
- each output gets an unminimized sum-of-products expression, straight from the minterms

Leaving the expressions unminimized is deliberate: the mapping from table row to
product term stays obvious and reviewable, and synthesis performs the optimization anyway.

## Install

Not on PyPI yet — install straight from GitHub:

```bash
# wheel attached to the latest release (recommended)
pip install https://github.com/AF936/tt2v/releases/download/v0.1.0/tt2v-0.1.0-py3-none-any.whl

# or directly from the repository
pip install git+https://github.com/AF936/tt2v.git

# or from a checkout, with test dependencies
pip install -e ".[dev]"
```

Requirements: Python 3.9–3.13 and `pandas>=2.0`. The generated code is plain Verilog-2001 and
has been simulated with Xilinx Vivado 2024.1 (Artix-7 `xc7a35tcsg324-1`).

## CSV format

One row per state, one column per signal. Column names decide the role:

| Column | Role |
|---|---|
| `Q0, Q1, Q2, Q3` (or `Q[0]..`) | current state bits |
| `D0, D1, D2, D3` | next state bits |
| anything else, values `0/1` | output ports |

```
Q3,Q2,Q1,Q0,D3,D2,D1,D0,R_NS,Y_NS,G_NS,R_EW,Y_EW,G_EW
0,0,0,0,0,0,0,1,1,0,0,0,0,1
0,0,0,1,0,0,1,0,1,0,0,0,0,1
...
```

UTF-8 with or without BOM is fine.

## CLI

```bash
tt2v generate TABLE.csv [-o DIR] [-m NAME] [--clk clk] [--rst rst_n] [--reset NAME=1 ...] [--stdout]
tt2v inspect  TABLE.csv
```

- `generate` writes `NAME.v` and `NAME_tb.v` into `-o` (default: current directory).
- `--reset NAME=V` sets the reset level of one output; repeat it as needed. Unlisted
  outputs reset to `0`.
- `--stdout` prints the module instead of writing files.
- `inspect` prints the detected columns and the derived equations without writing anything.

## Python API

```python
from tt2v import analyse, generate, load_table, write_sources

model = analyse(load_table("examples/machine1/state_machine.csv"))
print(model.input_columns)      # ['Q0', 'Q1', 'Q2', 'Q3']
print(model.output_equations["R_NS"])

module, testbench = generate(model, module_name="traffic_light_controller",
                             reset_values={"R_NS": 1, "R_EW": 1})
write_sources(module, testbench, "build", "traffic_light_controller")
```

`FsmModel` exposes `input_columns`, `d_columns`, `output_columns`, `d_equations`,
`output_equations` and `n_bits`, so you can post-process the equations before emitting RTL.

## Examples

`examples/` holds the three traffic-light controllers used to validate the tool:

| Example | Intersection | Outputs |
|---|---|---|
| `machine1` | four-way, straight through | 6 |
| `machine2` | T-junction with left turns | 12 |
| `machine3` | complex junction with left-turn pockets | 25 |

`expected/` contains the RTL generated for them. The test suite regenerates each one and
asserts **byte-for-byte equality**, so any change in output is caught immediately:

```bash
pytest
```

## How it works

1. `load_table` reads the CSV and normalizes values (`True`/`False`, whitespace, BOM).
2. `detect_columns` finds state bits by name, falling back to `log2(rows)` columns.
3. For each `D` and output column, `build_expression_for_output` collects the rows where
   the column is `1` and joins the corresponding minterms with `|`, each minterm
   containing every state bit.
4. `gen_verilog_module` injects the expressions into a module template; `gen_verilog_testbench`
   builds a clock/reset testbench that instantiates it.

No minimization, no state re-encoding, no external tools.

## Provenance

The algorithm and the three examples come from the paper *An Implementing Traffic Light
Signal Control Verilog-Based System* (CCNIS 2025, DOI
[10.1109/CCNIS69465.2025.00102](https://doi.org/10.1109/CCNIS69465.2025.00102)).
This package is the cleaned-up, installable form of the original script.

## Contributing & release

- Changelog: [CHANGELOG.md](CHANGELOG.md)
- Publishing to PyPI: [docs/RELEASING.md](docs/RELEASING.md)

## License

MIT — see [LICENSE](LICENSE).
