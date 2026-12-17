# Team electronics

KiCad projects, shared libraries and project template for our PCBs.

**KiCad version:** 10 (everyone uses the same major version)

## Contents

- [Golden rules](#golden-rules)
- [Git in two minutes](#git-in-two-minutes)
- [Repository layout](#repository-layout)
- [First-time setup](#first-time-setup)
- [Creating a new board](#creating-a-new-board)
- [Working on your board](#working-on-your-board)
- [Central libraries](#central-libraries)
- [Releasing a board](#releasing-a-board)
- [Troubleshooting](#troubleshooting)
- [Maintaining the repo](#maintaining-the-repo)

---

## Golden rules

> [!IMPORTANT]
> 1. **One board, one owner.** Ask before editing someone else's board.
> 2. **Board work goes on a branch** and reaches `main` through a pull request.
> 3. **Library additions go directly to `main`.**
> 4. **Close KiCad** before switching branches, pulling or updating from `main`.
> 5. **Never put this repo in Dropbox, OneDrive or Google Drive.**

---

## Git in two minutes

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

---

## Repository layout

```
├── README.md
├── .gitignore
├── .gitattributes
├── boards/
│   └── <board-name>/              # one KiCad project per board
├── lib/
│   ├── sym-lib-table              # shared list of symbol libraries
│   ├── R_0603.kicad_sym           # symbol libraries, by type and size
│   ├── C_0603.kicad_sym
│   ├── team.pretty/               # all footprints
│   ├── 3dmodels/                  # STEP files
│   └── blocks/team.kicad_blocks/  # design blocks
├── templates/
│   └── board-template/            # starting point for new boards
└── docs/
    └── interfaces.md              # connectors and pinouts between boards
```

### Who owns what

| Board | Owner |
|---|---|
| `<board-name>` | `<name>` |

---

## First-time setup

Do this once on each computer.

1. Create a GitHub account and ask to be added to the repo.
2. Install **KiCad 10** and **GitHub Desktop**, then sign in.
3. In GitHub Desktop, choose **File → Clone repository**. Pick a folder that isn't cloud-synced (on Windows, check that `Documents` isn't synced by OneDrive).
4. In KiCad, open **Preferences → Configure Paths** and set `KICAD_USER_TEMPLATE_DIR` to the `templates` folder of your clone.

> [!NOTE]
> Step 4 replaces your personal template folder. If you already have templates there, copy `board-template` into it instead.

The libraries need no setup: each board already points to them.

---

## Creating a new board

1. Switch to `main`, pull, and create a branch such as `power/first-schematic`.
2. In KiCad, choose **File → New Project from Template → User Templates → board-template**.
3. Save it so the project files end up directly in `boards/<board-name>/`. Use lowercase names with hyphens.
4. Check that you can place a team symbol and footprint.
5. Add the board to the [ownership table](#who-owns-what), then commit and publish your branch.

> [!WARNING]
> The library paths only work if the project is exactly two folders below the repo root.

---

## Working on your board

### Start a task

1. Switch to `main`, **Fetch origin**, then **Pull origin**.
2. **Current branch → New branch**, based on `main`, named `<board>/<task>`.
3. **Publish branch**.

### Every session

1. With KiCad closed: **Fetch origin**, then **Branch → Update from main**. This brings in new library parts without undoing your work.
2. Work in KiCad and save often.
3. After each logical step, check the changed files, write a message such as `power: route feedback loop` and **Commit**.
4. **Push origin** before you leave. It's also your backup.

### Open a pull request

1. Run **ERC** and **DRC**. Fix the errors or explain them.
2. Export the schematic as PDF and take screenshots of the layout and 3D view.
3. Commit, **Update from main**, and push.
4. **Branch → Create pull request**. GitHub opens in your browser.
5. Describe what changed and why, attach the files and pick a reviewer.
6. Make any requested fixes on the same branch and push. The PR updates itself.
7. After approval, **Merge pull request** and delete the branch.

> [!IMPORTANT]
> If you changed a connector, update `docs/interfaces.md` and get the other board's owner to approve.

---

## Central libraries

Each board links to the libraries in `lib/` through its **project** library tables. Paths start with `${KIPRJMOD}/../../lib/`, where `${KIPRJMOD}` is the folder of the open project. Never use a path starting with `C:/Users/...`.

| Library | Location | How boards link to it |
|---|---|---|
| Symbols | `lib/*.kicad_sym` | One **Table** entry pointing to `lib/sym-lib-table` |
| Footprints | `lib/team.pretty` | Project footprint table |
| Design blocks | `lib/blocks/team.kicad_blocks` | Project design block table |

The project template already contains all three.

### Adding to a library

Use this for new symbols, footprints, 3D models and design blocks.

1. Save, close KiCad and commit your board work.
2. Switch to `main`, **Fetch origin**, then **Pull origin**.
3. Open KiCad and create the item.
4. Check pinouts and footprint dimensions against the datasheet.
5. Close KiCad. Commit **only files in `lib/`**, for example `lib: add AP64351 buck regulator`, then **Push origin**.
6. Switch back to your branch and choose **Branch → Update from main**.

If you already created the item on your branch: commit your board files only, switch to `main` choosing **Bring my changes**, pull, and continue from step 5.

### Creating a new symbol library

For example, the first 0402 capacitor library. Follow the steps above, and at step 3:

1. In the Symbol Editor, create the library file in `lib/`.
2. If KiCad added it to the board's project table, remove that row.
3. In **Manage Symbol Libraries → Project Specific Libraries**, open the nested table and add the new file there, with a `${KIPRJMOD}/../../lib/` path.

Commit both the new `.kicad_sym` file and `lib/sym-lib-table`.

### 3D models

Put the file in `lib/3dmodels/` and set the footprint's model path to `${KIPRJMOD}/../../lib/3dmodels/<file>.step`.

### Design blocks

- Use only parts from the team libraries.
- Add only circuits that have been tested on a real board.
- Placed blocks are copies. If you fix one, tell the owners of boards that use it.

### Changing existing parts

> [!CAUTION]
> Don't change the pins or pads of a part someone may be using. Add a new part with a different name.

Placed symbols and footprints are copied into each design. Check what will change before running **Update from library** on a board.

---

## Releasing a board

1. Put the version (`v1.0`) in the title block and on the silkscreen.
2. Merge the final work into `main` through a pull request.
3. Switch to `main`, pull, and run ERC and DRC once more.
4. Export Gerbers, drill files, BOM and (for assembly) placement file into `boards/<board>/fab/`, then zip them.
5. Check the Gerbers in the Gerber Viewer.
6. On GitHub: **Releases → Draft a new release**. Create the tag `<board>-v1.0` on `main`, attach the zip, add notes and publish.

Never move or reuse a tag. A fix after ordering becomes `v1.1`.

To open an old version, download **Source code (zip)** from its release page into a separate folder.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| Conflict | Click **Abort merge** and ask for help. Don't edit KiCad files by hand. |
| Missing library | Check that the project is in `boards/<name>/` and look at its library tables. |
| Unwanted uncommitted changes | Right-click the file → **Discard changes**. This removes your edits. |
| Bad commit | In **History**, right-click it → **Revert changes in commit**. |
| Files changed that you didn't edit | KiCad sometimes rewrites project files. Don't commit changes outside your task. |

> [!TIP]
> Unsure? Ask before clicking. Committed work is very hard to lose; uncommitted work is easy to lose.

---

## Maintaining the repo

### Project template

Edit `templates/board-template/` through a pull request. It holds the library tables, title block and design rules.

The template is **copied** into new boards, so later changes don't affect existing ones.

### Git settings

`.gitignore`:

```gitignore
*.kicad_prl
fp-info-cache
*-backups/
_autosave-*
*.lck
*.bak
boards/*/fab/
```

`.gitattributes`:

```gitattributes
* text=auto
```

Don't require pull requests on `main` in the GitHub settings, or library commits will be blocked.
