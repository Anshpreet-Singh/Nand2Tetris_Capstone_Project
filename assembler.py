#!/usr/bin/env python3
"""Two-pass assembler for the Hack computer (Nand to Tetris, Project 6).

Personal parameter: K = 01
K % 3 = 1 -> invalid instructions are reported with their original line number.
Usage: python assembler.py input.asm [output.hack]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

K = 1

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
}
PREDEFINED.update({f"R{i}": i for i in range(16)})

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101",
}
JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}
SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")


class AssemblyError(Exception):
    """An assembly error that includes the original source line number."""


def source_lines(path: Path) -> list[tuple[int, str]]:
    """Return (original_line_number, cleaned_instruction) pairs."""
    result: list[tuple[int, str]] = []
    try:
        raw = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as exc:
        raise AssemblyError(f"Cannot read '{path}': {exc}") from exc

    for line_number, raw_line in enumerate(raw, start=1):
        line = raw_line.split("//", 1)[0].strip()
        if line:
            result.append((line_number, re.sub(r"\s+", "", line)))
    return result


def first_pass(lines: list[tuple[int, str]]) -> tuple[dict[str, int], list[tuple[int, str]]]:
    """Build label addresses and return only executable instructions."""
    symbols = PREDEFINED.copy()
    instructions: list[tuple[int, str]] = []
    rom_address = 0
    errors: list[str] = []

    for line_number, line in lines:
        if line.startswith("(") or line.endswith(")"):
            if not (line.startswith("(") and line.endswith(")") and line.count("(") == 1 and line.count(")") == 1):
                errors.append(f"Line {line_number}: invalid label declaration '{line}'")
                continue
            label = line[1:-1]
            if not SYMBOL_RE.fullmatch(label):
                errors.append(f"Line {line_number}: invalid label name '{label}'")
            elif label in symbols:
                errors.append(f"Line {line_number}: duplicate or reserved label '{label}'")
            else:
                symbols[label] = rom_address
        else:
            instructions.append((line_number, line))
            rom_address += 1

    if errors:
        raise AssemblyError("\n".join(errors))
    return symbols, instructions


def encode_a(value: str, symbols: dict[str, int], variables: dict[str, int], line_number: int) -> str:
    if value.isdigit():
        address = int(value)
    elif SYMBOL_RE.fullmatch(value):
        if value in symbols:
            address = symbols[value]
        elif value in variables:
            address = variables[value]
        else:
            address = 16 + len(variables)
            if address > 32767:
                raise AssemblyError(f"Line {line_number}: variable address space exhausted")
            variables[value] = address
    else:
        raise AssemblyError(f"Line {line_number}: invalid A-instruction '@{value}'")

    if not 0 <= address <= 32767:
        raise AssemblyError(f"Line {line_number}: A-instruction address must be between 0 and 32767")
    return f"{address:016b}"


def encode_c(instruction: str, line_number: int) -> str:
    if instruction.count(";") > 1 or instruction.count("=") > 1:
        raise AssemblyError(f"Line {line_number}: invalid instruction '{instruction}'")

    if ";" in instruction:
        left, jump = instruction.split(";", 1)
    else:
        left, jump = instruction, ""

    if "=" in left:
        dest, comp = left.split("=", 1)
    else:
        dest, comp = "", left

    if dest and (any(ch not in "ADM" for ch in dest) or len(set(dest)) != len(dest)):
        raise AssemblyError(f"Line {line_number}: invalid destination in '{instruction}'")
    if comp not in COMP:
        raise AssemblyError(f"Line {line_number}: invalid computation in '{instruction}'")
    if jump not in JUMP:
        raise AssemblyError(f"Line {line_number}: invalid jump field in '{instruction}'")

    dest_bits = (
        ("1" if "A" in dest else "0")
        + ("1" if "D" in dest else "0")
        + ("1" if "M" in dest else "0")
    )
    return "111" + COMP[comp] + dest_bits + JUMP[jump]


def assemble(source: Path) -> tuple[list[str], dict[str, int], dict[str, int]]:
    cleaned = source_lines(source)
    symbols, instructions = first_pass(cleaned)
    variables: dict[str, int] = {}
    machine_code: list[str] = []
    errors: list[str] = []

    for line_number, instruction in instructions:
        try:
            if instruction.startswith("@"):
                machine_code.append(encode_a(instruction[1:], symbols, variables, line_number))
            else:
                machine_code.append(encode_c(instruction, line_number))
        except AssemblyError as exc:
            errors.append(str(exc))

    if errors:
        # K % 3 == 1: report readable, original line numbers instead of a traceback.
        raise AssemblyError("\n".join(errors))
    return machine_code, symbols, variables


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print("Usage: python assembler.py input.asm [output.hack]", file=sys.stderr)
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2]) if len(sys.argv) == 3 else source.with_suffix(".hack")

    try:
        machine_code, labels_and_predefined, variables = assemble(source)
        output.write_text("\n".join(machine_code) + "\n", encoding="utf-8")
    except AssemblyError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"File error: {exc}", file=sys.stderr)
        return 1

    label_count = sum(1 for name in labels_and_predefined if name not in PREDEFINED)
    print(f"Assembled {len(machine_code)} instructions -> {output}")
    print(f"Labels: {label_count} | Variables: {len(variables)}")
    if variables:
        print("Variable addresses:")
        for name, address in variables.items():
            print(f"  {name}: RAM[{address}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
