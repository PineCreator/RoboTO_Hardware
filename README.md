# Team electronics

KiCad projects, shared libraries and project template for our PCBs.

**KiCad version:** 10 (everyone uses the same major version)

## Contents

- [How the repo is organized](#how-the-repo-is-organized)
- [How to work with Git](#how-to-work-with-git)
- [How to do your work](#how-to-do-your-work)
  - [Add a new project](#add-a-new-project)
  - [Save the project files](#save-the-project-files)
  - [Add a symbol to an existing library](#add-a-symbol-to-an-existing-library)
  - [Add a new symbol library](#add-a-new-symbol-library)
  - [Add a new footprint](#add-a-new-footprint)
  - [Open a pull request](#open-a-pull-request)
- [How the central library works](#how-the-central-library-works)

---

## How the repo is organized

```
├── README.md
├── .gitignore
├── .gitattributes
├── boards/
│   └── <board-name>/               # one KiCad project per board
├── lib/
│   ├── global-sym-lib-table        # shared list of symbol libraries
│   ├── sym_lib/                    # symbol libraries, by type and size
│   ├── RoboTO_FP.pretty/           # all footprints
│   ├── 3D_models/                  # STEP files
│   └── RoboTO_DB.kicad_blocks/     # design blocks
├── templates/
│   └── Default/                    # starting point for new boards
├── tools/
│   ├── update_sym_table.py         # guided helper for new symbol libraries
│   ├── update_sym_table.bat        # launcher for Windows
│   ├── update_sym_table.command    # launcher for macOS
│   └── update_sym_table.sh         # launcher for Linux
└── docs/                           # datasheets and documentation
```

| Folder | What it holds |
|---|---|
| `boards/` | One KiCad project per board. Each board has one owner. |
| `lib/` | Libraries shared by every board. |
| `templates/` | The project template new boards start from. |
| `tools/` | The helper script for adding symbol libraries. |
| `docs/` | Datasheets and other documentation. |

---

## How to work with Git

### The words you'll meet

| Word | Meaning |
|---|---|
| **Repository** | This folder and its whole history |
| **Clone** | Download the repo to your computer |
| **Commit** | Save a snapshot on your computer, with a message |
| **Push** | Send your commits to GitHub |
| **Fetch / Pull** | Check for / download other people's commits |
| **Branch** | A separate line of work |
| **`main`** | The shared branch |
| **Pull request (PR)** | A request to merge your branch into `main` |

> [!NOTE]
> Saving in KiCad is not a commit, and a commit is not a push. Others see your work only after you push it.

### Golden rules

> [!IMPORTANT]
> 1. **One board, one owner.** Ask before editing someone else's board.
> 2. **Board work goes on a branch** and reaches `main` through a pull request.
> 3. **Library additions go directly to `main`.**
> 4. **Close KiCad** before switching branches, pulling or updating from `main`.
> 5. **Never put this repo in Dropbox, OneDrive or Google Drive.**
> 6. **Never edit `lib/global-sym-lib-table` by hand.** The script in `tools/` writes it.

### First-time setup

Do this once on each computer.

1. Create a GitHub account and ask to be added to the repo.
2. Install **KiCad 10**, **GitHub Desktop** and **Python 3** (from python.org; the default options are fine). Sign in to GitHub Desktop.
3. In GitHub Desktop, choose **File → Clone repository**. Pick a folder that isn't cloud-synced (on Windows, check that `Documents` isn't synced by OneDrive).
4. In KiCad, open **Preferences → Configure Paths** and set `KICAD_USER_TEMPLATE_DIR` to the `templates` folder of your clone.

> [!NOTE]
> Step 4 replaces your personal template folder. If you already have templates there, copy `Default` into it instead.

The libraries need no setup: each board already points to them.

### If something goes wrong

| Problem | What to do |
|---|---|
| Conflict | Click **Abort merge** and ask for help. Don't edit KiCad files by hand. |
| Unwanted uncommitted changes | Right-click the file → **Discard changes**. This removes your edits. |
| Bad commit | In **History**, right-click it → **Revert changes in commit**. |
| Files changed that you didn't edit | KiCad sometimes rewrites project files. Don't commit changes outside your task. |
| A team library appears under **Global Libraries** | Delete that row in **Preferences → Manage Symbol/Footprint Libraries → Global Libraries**. The file stays; boards use the project tables. |
| Missing library in KiCad | Check that the project is directly in `boards/<name>/` and look at its library tables. |

> [!TIP]
> Unsure? Ask before clicking. Committed work is very hard to lose; uncommitted work is easy to lose.

---

## How to do your work

### Add a new project

1. In GitHub Desktop, switch to `main`, then **Fetch origin** and **Pull origin**.
2. In KiCad, choose **File → New Project from Template → User Templates → Default**.
3. Save it so the project files end up directly in `boards/<board_name>/`. Use lowercase names with underscores.
4. **Current branch → New branch**, based on `main`, named `<board>/<task>` (for example `power/first_schematic`).
5. Check that you can place a team symbol and footprint.
6. [Save the project files](#save-the-project-files) and click **Publish branch**.

> [!WARNING]
> The library paths only work if the project is exactly two folders below the repo root.

### Save the project files

You'll do this often. It applies to everything on your own board branch.

**At the start of each session**

1. With KiCad closed: **Fetch origin**, then **Branch → Update from main**. This brings in new library parts without undoing your work.

**Whenever you finish a step, and before you leave**

1. Save in KiCad (**File → Save**) and close KiCad.
2. In GitHub Desktop, check the list of changed files. Only files from your own board should appear.
3. Write a message that says what you did, such as `power: route feedback loop`, and click **Commit**.
4. Click **Push origin**. It's also your backup.

> [!NOTE]
> Other steps in this guide say "commit **only** the files in `boards/<board>/`". It means: do the steps above, but leave anything in `lib/` unticked.

### Add a symbol to an existing library

For a new symbol in a library that already exists in `lib/sym_lib/`. You create it while working on your board's branch, then move it to `main` afterwards.

1. On your board's branch, open the Symbol Editor in KiCad and add the symbol to the library. Use the library from the **project** list, not a global one.
2. Check the pinout against the datasheet, then save.
3. [Save the project files](#save-the-project-files), committing **only** your board's files. Leave everything in `lib/` unticked.
4. Switch to `main`, choosing **Bring my changes**.
5. **Fetch origin**, then **Pull origin**.
6. Commit **only the files in `lib/`**, with a message like `lib: add AP64351 buck regulator`, then **Push origin**.
7. Switch back to your branch and choose **Branch → Update from main**.

> [!CAUTION]
> Don't change the pins of a symbol someone may be using. Add a new symbol with a different name.

### Add a new symbol library

A new library (a new `.kicad_sym` file) has to be listed in the shared table, and KiCad also adds it to your board's own table by mistake. A script in `tools/` fixes both and tells you what to do in GitHub Desktop at every step.

> [!CAUTION]
> **Create the library as a Project library, never as a Global one.** A global library exists only on your computer: nobody else can use it, and the script doesn't see it. When KiCad asks where to add the new library, choose **Project**.
>
> If you added it as Global by mistake, open **Preferences → Manage Symbol Libraries → Global Libraries** and delete its row. This removes only the entry, not the file, so you can continue with the steps below.

**Before you start**

1. You are on your board's branch.
2. In the Symbol Editor, choose **File → New Library**, select the **Project** table (**not Global**) and save the file in `lib/sym_lib/`.
3. Create your symbols and save.

**Run the launcher for your system**

| System | Launcher |
|---|---|
| Windows | Double-click `tools/update_sym_table.bat` |
| macOS | Double-click `tools/update_sym_table.command` |
| Linux | Right-click `tools/update_sym_table.sh` → **Run as a Program** |

**What happens**

| Step | What the script does | What you do |
|---|---|---|
| 1 | Shows your branch | Confirm it's your board's branch |
| 2 | Waits until KiCad is closed | Save and close KiCad |
| 3 | Lists the new libraries and cleans your board's table | [Save the project files](#save-the-project-files), committing **only** your board's files |
| 4 | Waits until you're on `main` | Switch to `main`, choosing **Bring my changes** |
| 5 | | **Fetch origin** and **Pull origin** |
| 6 | Asks to confirm, then rewrites `lib/global-sym-lib-table` | Answer `y` |
| 7 | Suggests a commit message | Commit all files in `lib/`, then **Push origin** |
| 8 | Waits until you're back on your branch | Switch back to your branch |
| 9 | | **Branch → Update from main** |
| 10 | | **Push origin** for your branch |

> [!TIP]
> Keep the window open until the end. Type **Q** at any prompt to quit. If you close it half way, switch to `main` and run it again: it continues from step 5.

### Add a new footprint

Same idea: you create it on your board's branch, then move it to `main`.

1. On your board's branch, open the Footprint Editor in KiCad and create the footprint in the `RoboTO_FP` library from the **project** list, not a global one.
2. Check the dimensions against the datasheet.
3. If it has a 3D model, put the STEP file in `lib/3D_models/` and set the model path in the footprint's properties to `${KIPRJMOD}/../../lib/3D_models/<file>.step`. Save.
4. [Save the project files](#save-the-project-files), committing **only** your board's files. Leave everything in `lib/` unticked.
5. Switch to `main`, choosing **Bring my changes**.
6. **Fetch origin**, then **Pull origin**.
7. Commit **only the files in `lib/`**, with a message like `lib: add SOT-23-6 footprint`, then **Push origin**.
8. Switch back to your branch and choose **Branch → Update from main**.

> [!CAUTION]
> Don't change the pads of a footprint someone may be using. Add a new footprint with a different name.

### Open a pull request

1. [Save the project files](#save-the-project-files) so everything is committed.
2. Run **ERC** on the schematic and **DRC** on the PCB. Fix the errors or explain them.
3. Export the schematic as PDF and take screenshots of the layout and 3D view.
4. **Fetch origin**, **Branch → Update from main**, and push.
5. **Branch → Create pull request**. GitHub opens in your browser.
6. Describe what changed and why, attach the files and pick a reviewer.
7. Make any requested fixes on the same branch and push. The PR updates itself.
8. After approval, click **Merge pull request** and delete the branch.

> [!IMPORTANT]
> If you changed a connector, tell the owner of the board on the other side, and get their approval.

---

## How the central library works

### What's in it

| Library | Location | How boards link to it |
|---|---|---|
| Symbols | `lib/sym_lib/*.kicad_sym` | One **Table** entry pointing to `lib/global-sym-lib-table` |
| Footprints | `lib/RoboTO_FP.pretty` | Project footprint table |

The `Default` template already contains these links, so a new board needs no setup.

### Why every board has its own library tables

KiCad keeps a list of libraries (a "table") in two places: its global settings, which are different on every computer, and the project folder, which is part of the repo. We use the project tables, because they travel with the repo: clone it, open a board, and the libraries are there.

Paths in these tables start with `${KIPRJMOD}/../../lib/`. `${KIPRJMOD}` is the folder of the open project, so the path works on every computer. Never use a path starting with `C:/Users/...`.

### One list for all the symbol libraries

We have many symbol libraries (by part type and size), and listing them in every board would be tedious. Instead:

- `lib/global-sym-lib-table` lists all of them once.
- Each board's own table has a single row of type **Table**, which points to that shared list.

When a library is added to the shared list, every board sees it after the next **Update from main**.

### What the script does

New libraries are always created in the project scope, never as global libraries, so that they are part of the repo.

The shared list is generated, never edited by hand. When you create a new symbol library, the script:

- **Rebuilds** `lib/global-sym-lib-table` from the files in `lib/sym_lib/`, showing you what is new before it writes anything.
- **Cleans your board's table**, removing the row KiCad added for the new library, since the shared list already includes it.
- **Checks that KiCad is closed**, because KiCad can overwrite the tables when it saves.
- **Checks which branch you're on**, so the files end up in the right place.
- **Tells you what to do in GitHub Desktop** and waits for you at each step.

It can see your branch and whether KiCad is open, but not your commits, pulls or pushes. For those it only waits, so follow its instructions carefully.

Placed symbols and footprints are copied into each design, so changing a library doesn't change finished boards. It does if someone runs **Update symbols / footprints from library**, so check what will change first.
