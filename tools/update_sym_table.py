"""Keep the symbol library tables in order.

1. Compares lib/global-sym-lib-table with the libraries in lib/sym_lib/, shows what is
   new (or gone) and, after you confirm, rewrites the shared table.
2. Asks which board you are working on and removes from that board's
   global-sym-lib-table the rows already listed in the shared table (KiCad adds
   them there when you create a new library).

Keep this file in the tools/ folder of the repo. It refuses to run while KiCad is open.
"""
import csv
import os
import re
import subprocess
from pathlib import Path

# Paths are relative to this script, so it works on every computer
ROOT = Path(__file__).resolve().parent.parent
LIB_DIR = ROOT / "lib"
SYM_DIR = LIB_DIR / "sym_lib"
SHARED_TABLE = LIB_DIR / "global-sym-lib-table"
BOARDS_DIR = ROOT / "boards"

# Names of the KiCad programs that can write to the library tables
KICAD_PROCESSES = {"kicad", "eeschema", "pcbnew"}

NAME_RE = re.compile(r'\(name "([^"]*)"\)')
URI_RE = re.compile(r'\(uri "([^"]*)"\)')


def running_kicad():
    """Return the KiCad programs that are running, or None if it can't be checked."""
    try:
        if os.name == "nt":                      # Windows
            out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True,
                                 text=True, errors="replace", check=True).stdout
            names = [row[0] for row in csv.reader(out.splitlines()) if row]
        else:                                    # macOS and Linux
            out = subprocess.run(["ps", "-A", "-o", "comm="], capture_output=True,
                                 text=True, errors="replace", check=True).stdout
            names = out.splitlines()
    except (OSError, subprocess.CalledProcessError):
        return None

    found = set()
    for name in names:
        # Keep only the program name: no folders, no ".exe", lowercase
        base = name.strip().replace("\\", "/").split("/")[-1].lower()
        if base.endswith(".exe"):
            base = base[:-4]
        if base in KICAD_PROCESSES:
            found.add(base)
    return sorted(found)


def wait_until_kicad_is_closed():
    """Block until KiCad is closed. Return False if the user quits instead."""
    while True:
        found = running_kicad()
        if found == []:
            return True

        print("\n" + "!" * 60)
        if found is None:
            print("  WARNING: could not check whether KiCad is running.")
            print("  Make sure KiCad is completely closed.")
            print("!" * 60)
            answer = input("\nType YES to continue, or Q to quit: ").strip().lower()
            if answer == "yes":
                return True
        else:
            print("  WARNING: KiCad is open (" + ", ".join(found) + ").")
            print("  If it saves while this script runs, it can undo the changes.")
            print("  Save your work and close KiCad completely.")
            print("!" * 60)
            answer = input("\nPress Enter to check again, or type Q to quit: ").strip().lower()
        if answer == "q":
            return False


def resolve(path, project_dir):
    """Turn a path as written in a table into a comparable absolute path.

    The same file can be written in different ways (relative to the project,
    absolute, with extra ../), so we compare where the path points, not the text.
    """
    path = path.replace("${KIPRJMOD}", str(project_dir))
    return os.path.normcase(os.path.realpath(path))


def read_row(line):
    """Return (nickname, path as written) for a library row, or None for any other line."""
    name, uri = NAME_RE.search(line), URI_RE.search(line)
    if line.lstrip().startswith("(lib ") and name and uri:
        return name.group(1), uri.group(1)
    return None


def make_row(name):
    uri = "${KIPRJMOD}/../../lib/sym_lib/" + name + ".kicad_sym"
    return f'\t(lib (name "{name}") (type "KiCad") (uri "{uri}") (options "") (descr ""))'


def library_names():
    """Names of the libraries in the folder, sorted ignoring case (same order on every computer)."""
    return sorted((f.stem for f in SYM_DIR.glob("*.kicad_sym")), key=str.lower)


def names_in_shared_table():
    """Names listed in the current shared table (empty if there is no table yet)."""
    if not SHARED_TABLE.exists():
        return []
    lines = SHARED_TABLE.read_text(encoding="utf-8").splitlines()
    return [row[0] for row in map(read_row, lines) if row]


def shared_pairs(names):
    """The set of (nickname, resolved file path) pairs for the libraries in the folder."""
    # A set answers "is this pair in it?" quickly, however large it grows
    return {(name, resolve(str(SYM_DIR / (name + ".kicad_sym")), ROOT)) for name in names}


def write_shared_table(names):
    lines = ["(sym_lib_table", "\t(version 7)"] + [make_row(n) for n in names] + [")"]
    SHARED_TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def update_shared_table(names):
    """Show what changed, ask for confirmation and rewrite the table.

    Return False if the user declines, True otherwise.
    """
    in_table = set(names_in_shared_table())
    in_folder = set(names)
    new = [n for n in names if n not in in_table]
    gone = sorted(in_table - in_folder, key=str.lower)

    if not new and not gone:
        print("The shared table is already up to date.")
        return True

    if new:
        print(f"Found {len(new)} new {'library' if len(new) == 1 else 'libraries'}:")
        for name in new:
            print("  + " + name)
    if gone:
        print(f"\n{len(gone)} {'library is' if len(gone) == 1 else 'libraries are'} "
              f"in the table but no longer in the folder, and will be removed:")
        for name in gone:
            print("  - " + name)

    if input("\nUpdate the shared table? (y/n): ").strip().lower() not in ("y", "yes"):
        print("Nothing was changed.")
        return False

    write_shared_table(names)
    print(f"Shared table updated: {len(new)} added, {len(gone)} removed.")
    return True


def choose_board():
    """Show the boards that have a table and return the chosen table (or None)."""
    tables = sorted(BOARDS_DIR.glob("*/sym-lib-table"))
    if not tables:
        print("No boards with a sym-lib-table found.")
        return None

    print("\nWhich board are you working on?")
    for number, table in enumerate(tables, start=1):
        print(f"  {number}. {table.parent.name}")

    choice = input("Board number (Enter to skip): ").strip()

    # The range check matters: tables[-1] is valid in Python, so 0 would
    # silently pick the last board without it
    if choice.isdecimal() and 1 <= int(choice) <= len(tables):
        return tables[int(choice) - 1]
    if choice:
        print("Not a valid number, no board was changed.")
    return None


def clean_board_table(table, shared):
    """Remove rows that are identical to a shared one; leave everything else."""
    lines = table.read_text(encoding="utf-8").splitlines(keepends=True)
    shared_names = {name for name, _ in shared}
    kept, removed = [], []

    for line in lines:
        row = read_row(line)
        # Same nickname and same file, however the path is written: a duplicate
        if row and (row[0], resolve(row[1], table.parent)) in shared:
            removed.append(row[0])
        else:
            kept.append(line)
            if row and row[0] in shared_names:
                print(f"  Warning: '{row[0]}' has the same name as a shared "
                      f"library but points to a different file. Left as it is.")

    board = table.parent.name
    if removed:
        table.write_text("".join(kept), encoding="utf-8", newline="")
        print(f"\nRemoved from {board}'s table:")
        for name in removed:
            print("  " + name)
    else:
        print(f"\nNo duplicate rows in {board}'s table.")


def main():
    if not wait_until_kicad_is_closed():
        print("Nothing was changed.")
        return

    names = library_names()
    if not names:
        print(f"No libraries found in {SYM_DIR}\nNothing was changed.")
        return

    if not update_shared_table(names):
        return

    table = choose_board()
    if table:
        clean_board_table(table, shared_pairs(names))


try:
    main()
except Exception as error:
    print(f"Something went wrong: {error}")

input("\nPress Enter to close...")