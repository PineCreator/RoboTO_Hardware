"""Rebuild lib/sym-lib-table from the libraries in lib/sym_lib/.

Keep this file in the tools/ folder of the repo and double-click it.
"""
from pathlib import Path

# Paths are relative to this script, so it works on every computer
LIB_DIR = Path(__file__).resolve().parent.parent / "lib"
SYM_DIR = LIB_DIR / "sym_lib"
TABLE = LIB_DIR / "sym-lib-table"


def make_row(name):
    uri = "${KIPRJMOD}/../../lib/sym_lib/" + name + ".kicad_sym"
    return f'\t(lib (name "{name}") (type "KiCad") (uri "{uri}") (options "") (descr ""))'


def main():
    # Sorted ignoring case, so the order is the same on every computer
    names = sorted((f.stem for f in SYM_DIR.glob("*.kicad_sym")), key=str.lower)

    if not names:
        print(f"No libraries found in {SYM_DIR}\nThe table was NOT changed.")
        return

    lines = ["(sym_lib_table", "\t(version 7)"]
    lines += [make_row(name) for name in names]
    lines.append(")")

    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    print(f"Table updated with {len(names)} libraries:")
    for name in names:
        print("  " + name)


try:
    main()
except Exception as error:
    print(f"Something went wrong: {error}")

input("\nPress Enter to close...")