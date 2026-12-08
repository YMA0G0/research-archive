#!/usr/bin/env python3
"""Extract disassembly for each function from engine.pyc"""

import marshal
import dis
import os

PYC_PATH = "src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/train/__pycache__/engine.cpython-314.pyc"
OUT_DIR = "disassembly"

def load_code(path):
    with open(path, "rb") as f:
        data = f.read()
    # Skip 16-byte pyc header
    return marshal.loads(data[16:])

def get_code_objects(code_obj, path=""):
    """Find all code objects in the module."""
    results = []
    for c in code_obj.co_consts:
        if hasattr(c, "co_name"):
            results.append((path + "." + c.co_name, c))
            results.extend(get_code_objects(c, path + "." + c.co_name))
    return results

def disassemble_code(code_obj, name):
    """Disassemble a single code object."""
    with open(f"{OUT_DIR}/{name}.disasm", "w") as f:
        f.write(f"=== {name} ===\n")
        f.write(f"argcount={code_obj.co_argcount}, kwonlyargcount={code_obj.co_kwonlyargcount}\n")
        f.write(f"nlocals={code_obj.co_nlocals}\n")
        f.write(f"varnames={code_obj.co_varnames}\n")
        f.write(f"names={code_obj.co_names}\n")
        f.write(f"disassembly:\n")
        for instr in dis.get_instructions(code_obj):
            f.write(f"    {instr.offset:4} {instr.opname:30} {instr.argrepr}\n")
    print(f"Disassembled: {name}")

def main():
    code = load_code(PYC_PATH)
    code_objects = get_code_objects(code)
    
    # Create disassembly directory
    os.makedirs(OUT_DIR, exist_ok=True)
    
    for name, code_obj in code_objects:
        disassemble_code(code_obj, name)

if __name__ == "__main__":
    main()