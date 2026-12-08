#!/usr/bin/env python3
"""Decompile engine.pyc bytecode back to Python source code."""

import marshal
import dis

PYC_PATH = "PDOV3/src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/train/__pycache__/engine.cpython-314.pyc"
OUT_PATH = "src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/train/engine.py"


def load_code(path):
    with open(path, "rb") as f:
        data = f.read()
    # Skip 16-byte pyc header
    return marshal.loads(data[16:])


def disassemble_all(code_obj, depth=0):
    """Recursively disassemble all code objects."""
    prefix = "  " * depth
    print(f"{prefix}=== {code_obj.co_name} ===")
    print(f"{prefix}  argcount={code_obj.co_argcount}, kwonlyargcount={code_obj.co_kwonlyargcount}")
    print(f"{prefix}  nlocals={code_obj.co_nlocals}")
    print(f"{prefix}  varnames={code_obj.co_varnames}")
    print(f"{prefix}  names={code_obj.co_names}")
    print(f"{prefix}  freevars={code_obj.co_freevars}")
    print(f"{prefix}  cellvars={code_obj.co_cellvars}")
    print(f"{prefix}  consts:")
    for i, c in enumerate(code_obj.co_consts):
        if hasattr(c, "co_name"):
            print(f"{prefix}    {i}: <code {c.co_name}>")
        else:
            print(f"{prefix}    {i}: {repr(c)[:120]}")
    print(f"{prefix}  disassembly:")
    for instr in dis.get_instructions(code_obj):
        print(f"{prefix}    {instr.offset:4} {instr.opname:30} {instr.argrepr}")
    print()
    for c in code_obj.co_consts:
        if hasattr(c, "co_name"):
            disassemble_all(c, depth + 1)


if __name__ == "__main__":
    code = load_code(PYC_PATH)
    disassemble_all(code)
