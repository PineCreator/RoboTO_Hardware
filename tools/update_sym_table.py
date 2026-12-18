"""Guided helper for adding a new symbol library to the team repo.

It checks what it can (KiCad closed, current branch), changes the library
tables for you, and tells you what to do in GitHub Desktop at every step.

Steps (from a board branch):
  1. confirm your branch   
  2. save and close KiCad   
  3. clean the board's table
  4. switch to main        
  5. pull                   
  6. rewrite the shared table
  7. commit and push main  
  8. back to your branch    
  9. update from main
 10. push your branch

Started on main, it continues from step 5. Type Q at any prompt to quit.
Keep this file in the tools/ folder of the repo.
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

MAIN_BRANCH = "main"

# Names of the KiCad programs that can write to the library tables
KICAD_PROCESSES = {"kicad", "eeschema", "pcbnew"}

NAME_RE = re.compile(r'\(name "([^"]*)"\)')
URI_RE = re.compile(r'\(uri "([^"]*)"\)')


# ---------------------------------------------------------------- prompts

class Stop(Exception):
    """Raised to end the script early, with a message for the user."""


def ask(prompt):
    answer = input(prompt).strip()
    if answer.lower() == "q":
        raise Stop("You quit. Run the script again to continue.")
    return answer


def pause(message):
    print(message)
    ask("Press Enter when done (Q to quit): ")


def yes_no(question):
    return ask(f"{question} (y/n): ").lower() in ("y", "yes")


def step(title):
    print("\n" + "=" * 60 + f"\n  {title}\n" + "=" * 60)


# ------------------------------------------------------------ KiCad check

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
    """Block until KiCad is closed."""
    while True:
        found = running_kicad()
        if found == []:
            return

        print("\n" + "!" * 60)
        if found is None:
            print("  WARNING: could not check whether KiCad is running.")
            print("  Make sure KiCad is completely closed.")
            print("!" * 60)
            if ask("\nType YES to continue, or Q to quit: ").lower() == "yes":
                return
        else:
            print("  WARNING: KiCad is open (" + ", ".join(found) + ").")
            print("  If it saves while this script runs, it can undo the changes.")
            print("  Save your work and close KiCad completely.")
            print("!" * 60)
            ask("\nPress Enter to check again, or type Q to quit: ")


# ----------------------------------------------------------- branch check

def current_branch():
    """Name of the branch checked out in the repo, or None if it can't be read."""
    try:
        head = (ROOT / ".git" / "HEAD").read_text(encoding="utf-8").strip()
    except OSError:
        return None
    prefix = "ref: refs/heads/"
    return head[len(prefix):] if head.startswith(prefix) else None


def wait_for_branch(is_ok, instruction):
    """Block until the current branch satisfies is_ok(branch). Return the branch."""
    while True:
        branch = current_branch()
        if branch is not None and is_ok(branch):
            return branch

        print("\n" + instruction)
        if branch is None:
            print("\nCould not read the current branch from the repo.")
            if ask("Type YES if you have done it, or press Enter to check again: ").lower() == "yes":
                return None
        else:
            print(f"\nYou are currently on '{branch}'.")
            ask("Press Enter to check again (Q to quit): ")


# ------------------------------------------------------------ table files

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
    names = sorted((f.stem for f in SYM_DIR.glob("*.kicad_sym")), key=str.lower)
    if not names:
        raise Stop(f"No libraries found in {SYM_DIR}\nNothing was changed.")
    return names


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


def compare_tables(names):
    """Return (new, gone): libraries missing from the table, and table rows without a file."""
    in_table = set(names_in_shared_table())
    new = [n for n in names if n not in in_table]
    gone = sorted(in_table - set(names), key=str.lower)
    return new, gone


def print_changes(new, gone):
    if new:
        print(f"Found {len(new)} new {'library' if len(new) == 1 else 'libraries'}:")
        for name in new:
            print("  + " + name)
    if gone:
        print(f"\n{len(gone)} {'library is' if len(gone) == 1 else 'libraries are'} "
              f"in the table but no longer in the folder, and will be removed:")
        for name in gone:
            print("  - " + name)


def update_shared_table(names):
    """Show what changed, ask for confirmation and rewrite the table. Return (new, gone)."""
    new, gone = compare_tables(names)
    if not new and not gone:
        print("The shared table is already up to date.")
        return new, gone

    print_changes(new, gone)
    if not yes_no("\nUpdate the shared table?"):
        raise Stop("The shared table was not changed.")

    lines = ["(sym_lib_table", "\t(version 7)"] + [make_row(n) for n in names] + [")"]
    SHARED_TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Shared table updated: {len(new)} added, {len(gone)} removed.")
    return new, gone


def choose_board():
    """Show the boards that have a table and return the chosen table (or None)."""
    tables = sorted(BOARDS_DIR.glob("*/sym-lib-table"))
    if not tables:
        print("No boards with a sym-lib-table found.")
        return None

    print("\nWhich board are you working on?")
    for number, table in enumerate(tables, start=1):
        print(f"  {number}. {table.parent.name}")

    choice = ask("Board number (Enter to skip): ")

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


def commit_message(new, gone):
    parts = []
    if new:
        parts.append("add " + ", ".join(new))
    if gone:
        parts.append("remove " + ", ".join(gone))
    return "lib: " + "; ".join(parts) if parts else "lib: update libraries"


# ------------------------------------------------------------- the phases

def prepare_board_branch(branch):
    """Steps 1 and 2: confirm the branch, save and close KiCad. Return the board branch."""
    step("1. Your branch")
    print(f"You are on branch: {branch or 'unknown'}")
    if not yes_no("Is this your board's branch?"):
        before = branch
        branch = wait_for_branch(
            lambda b: b not in (MAIN_BRANCH, before),
            "In GitHub Desktop, click 'Current Branch' and choose your board's branch.\n"
            "If asked what to do with your changes, choose 'Bring my changes'.\n"
            "If Desktop shows an error, save again in KiCad, close it and try again.")

    step("2. Save and close KiCad")
    pause("Save your work in KiCad (File -> Save), then close KiCad completely.")
    wait_until_kicad_is_closed()
    return branch


def clean_board_phase():
    """Step 3: show the new libraries, clean the board's table, commit the board files."""
    step("3. Board files")
    names = library_names()
    new, gone = compare_tables(names)
    if not new and not gone:
        raise Stop("No new libraries found.\n"
                   "Did you create the library inside lib/sym_lib/ and save it?")
    print_changes(new, gone)

    table = choose_board()
    if table:
        clean_board_table(table, shared_pairs(names))
        where = f"inside boards/{table.parent.name}/"
    else:
        where = "that belong to your board (not the ones in lib/)"

    pause(f"\nIn GitHub Desktop, commit ONLY the files {where}.\n"
          f"Use a message describing your board work.\n"
          f"Leave everything in lib/ unticked: it goes to main next.")


def switch_to_main():
    step("4. Switch to main")
    wait_for_branch(
        lambda b: b == MAIN_BRANCH,
        f"In GitHub Desktop, click 'Current Branch' and choose '{MAIN_BRANCH}'.\n"
        "If asked what to do with your changes, choose 'Bring my changes'.\n"
        "If Desktop shows an error, save again in KiCad, close it and try again.")


def update_main():
    """Steps 5 to 7: pull, rewrite the shared table, commit and push main."""
    step("5. Pull main")
    pause("In GitHub Desktop, click 'Fetch origin', then 'Pull origin' if it is offered.")

    step("6. Shared table")
    wait_until_kicad_is_closed()
    new, gone = update_shared_table(library_names())

    step("7. Commit and push main")
    pause(f"In GitHub Desktop, commit ALL the files in lib/ with the message:\n\n"
          f"    {commit_message(new, gone)}\n\n"
          f"Then click 'Push origin'. If other files appear, leave them unticked.")


def back_to_board_branch(board_branch):
    """Steps 8 to 10: return to the board branch, update it from main, push it."""
    step("8. Back to your branch")
    if board_branch is None:
        if not yes_no("Do you want to update a board branch now?"):
            return
        wait_for_branch(lambda b: b != MAIN_BRANCH,
                        "In GitHub Desktop, click 'Current Branch' and choose your board's branch.")
    else:
        wait_for_branch(lambda b: b == board_branch,
                        f"In GitHub Desktop, click 'Current Branch' and choose '{board_branch}'.")

    step("9. Update from main")
    pause("Click 'Fetch origin', then 'Branch -> Update from main'.\n"
          "If Desktop reports a conflict, choose 'Abort merge' and ask for help.")

    step("10. Push your branch")
    pause("Click 'Push origin' to publish your branch.")


def main():
    print("Library helper. Keep this window open until the end.\n"
          "Type Q at any prompt to quit.")

    branch = current_branch()
    if branch == MAIN_BRANCH:
        print(f"\nYou are on {MAIN_BRANCH}, so the script continues from the pull step.")
        wait_until_kicad_is_closed()
        board_branch = None
    else:
        board_branch = prepare_board_branch(branch)
        clean_board_phase()
        switch_to_main()

    update_main()
    back_to_board_branch(board_branch)
    print("\nAll done.")


def run():
    try:
        main()
    except Stop as stop:
        print(f"\n{stop}")
    except Exception as error:
        print(f"\nSomething went wrong: {error}")
    input("\nPress Enter to close...")


if __name__ == "__main__":
    run()