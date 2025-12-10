# Assembler

This repository contains an educational, small 16-bit CPU implemented in VHDL together with a simple assembler written in Python and example memory initialization files (.mif). The design is targeted for simulation and FPGA experimentation (the provided `ProgramROM.vhd` is a Quartus/Altera megafunction wrapper generated with an init file).

This README is intentionally technical: it explains the components, instruction encoding at a glance, how to assemble example programs, and how to simulate the ALU and CPU with common tools.

## What this project contains

- `cpu.vhd` — Top-level CPU architecture: fetch/decode/execute pipeline implemented as a small FSM. Exposes debug outputs (PC, IR, registers RA..RE) and uses `ProgramROM`, `DataRAM`, and the `alu` component.
- `alu.vhd` — ALU implementation with arithmetic, logical, shift/rotate, and pass operations. Produces condition flags (Zero, Overflow, Negative, Carry) in a 4-bit `cr` output.
- `ProgramROM.vhd` — Wizard-generated Altera/Quartus ROM wrapper (uses `fibonacci.mif` by default in the generic map). ROM organization: 256 words × 16-bit.
- `DataRAM.vhd` — RAM module used by the CPU for data and stack (read/write, 256 × 16-bit).
- `alutestbench.vhd` — VHDL testbench for the ALU with many vector cases and a small clock generator.
- `assembler.py` — 2-pass assembler that converts the human-readable assembly into a `.mif` program memory file that `ProgramROM` (or an FPGA tool) can load. Usage: `python assembler.py <input.asm> <output_name>` which writes `<output_name>.mif`.
- `.mif` and `.txt` examples: `fib.mif`, `main.mif`, `recursive.mif` and their corresponding assembly `.txt` versions like `fibonacci.txt`, `main.txt`, `recursive.txt`.

## High-level CPU summary

- Instruction width: 16 bits.
- Program memory: 256 × 16-bit words (address is 8 bits). `ProgramROM` is instantiated with `numwords_a => 256`.
- Registers: RA, RB, RC, RD, RE (16-bit each); SP and PC are 8-bit; CR is 4-bit condition register.
- Stack: SP references data RAM; push/pop are supported.
- I/O: `iport` (8-bit input), `oport` (16-bit output) signals exist on `cpu.vhd` for simple external IO.

The instruction encoding is implemented by `assembler.py` and matched in `cpu.vhd`'s decode. The assembler produces a .mif file with `DEPTH = 256` and `WIDTH = 16`.

## Assembler usage

The included `assembler.py` implements a simple two-pass assembler for this CPU's assembly language. It supports labels and a modest instruction set (load/store, branches, arithmetic, stack ops, move/movei, input/output, call/return/halt, etc.). Some highlights:

- Run: `python assembler.py program.txt program` → generates `program.mif`.
- The assembler outputs a MIF formatted file with:
  - DEPTH = 256
  - WIDTH = 16
  - ADDRESS_RADIX = HEX
  - DATA_RADIX = BIN

- Label rules: a label is a symbol followed by a colon on its own line. Immediate and addresses are decimal by default (Python's `int()` supports 0x for hex if used).

Example:

```zsh
python assembler.py fibonacci.txt fibonacci
# creates fibonacci.mif
```

The produced `.mif` is suitable for substituting into `ProgramROM.vhd` (or for use with Quartus or other tools that support MIFs).

## Quick simulation (GHDL)

Below are example commands to compile and run the ALU testbench using GHDL (common on macOS via brew). Adjust filenames if you add a CPU testbench.

1) Analyze (compile) the VHDL sources:

```zsh
ghdl -a alu.vhd alutestbench.vhd
```

2) Elaborate the testbench entity:

```zsh
ghdl -e alutestbench
```

3) Run the testbench and produce a VCD waveform (optional):

```zsh
ghdl -r alutestbench --vcd=alutest.vcd
# open alutest.vcd in a waveform viewer such as gtkwave
```

To simulate the full CPU you'll need or create a CPU testbench that instantiates `cpu` and wires `ProgramROM` and `DataRAM` suitably (or point `ProgramROM` to the `.mif` you generated). Because `ProgramROM.vhd` is a Quartus-generated wrapper, simulation with GHDL may require the Altera/Quartus simulation libraries or replacing `ProgramROM` with a simple behavioral ROM for simulation.

Example approach to simulate CPU without Altera libraries:

- Create a small `BehavioralROM.vhd` that reads a provided `.mif` at elaboration or that hard-codes the `.mif` contents into a VHDL ROM array. Replace the `ProgramROM` component instantiation with `BehavioralROM` in a simulation-only testbench.

## Notes about `ProgramROM.vhd`

- `ProgramROM.vhd` is an Altera/Quartus generated file using `altsyncram` with `init_file => "fibonacci.mif"`. If you're targeting an FPGA project with Quartus, you can keep the MIF and the wizard file.
- If you simulate with GHDL or another tool that does not have Altera libraries, either:
  - Install the Altera simulation libraries (not always feasible), or
  - Replace `ProgramROM` with a small behavioral ROM (recommended for quick testing).

## Files and purpose (quick reference)

- `assembler.py` — assembler (input: text assembly, output: `.mif`).
- `cpu.vhd` — CPU top-level FSM, register file, and control logic.
- `alu.vhd` — ALU implementation and condition flag generation.
- `ProgramROM.vhd` — Quartus ROM wrapper (uses a .mif to initialize program memory).
- `DataRAM.vhd` — RAM used for data/stack.
- `alutestbench.vhd` — ALU testbench.
- `*.mif`, `*.txt` — example program memory and their assembly sources.

## Instruction/encoding notes (where to look)

- The assembler's encoding logic is in `assembler.py` (function `pass2`) — look there for the exact opcodes and register bitfields. The CPU decode and datapath implementation are in `cpu.vhd` (see `execute_inSetup`, `execute_inALU`, and `execute_inWrite` states).

## Suggested next steps / improvements

- Add a cpu testbench that connects `cpu` to a simple behavioral ROM (generated from your `.mif`) and exposes `oport` to the console in simulation.
- Add a small script that converts assembler `.mif` output into a VHDL ROM initialiser package (for easy GHDL simulation without Altera libraries).
- Add basic unit tests or regression scripts to assemble and simulate the included examples automatically.
