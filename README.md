# RoboTO\_Hardware

Repo for the team's electronics PCBs and projetcs

\# Team electronics



KiCad projects and the shared component library for our PCBs.



\*\*KiCad version:\*\* `X.Y` (fill in; everyone uses the same major version)



\## The rules in short



1\. One board, one owner. Don't edit someone else's board without agreeing with them first.

2\. Board work happens on a branch and reaches `main` through a pull request.

3\. Library parts go directly to `main`.

4\. Close KiCad before switching branches, pulling or updating from `main`.

5\. Never keep this repository inside Dropbox, OneDrive or Google Drive.



\## Words you'll meet



| Word | Meaning |

|---|---|

| Repository (repo) | This folder and its whole history |

| Clone | Download the repo to your computer |

| Commit | Save a snapshot on your computer, with a short message |

| Push | Send your commits to GitHub |

| Fetch / Pull | Check for / download other people's commits |

| Branch | A separate line of work that doesn't affect others |

| `main` | The shared, reviewed branch |

| Pull request (PR) | A request to merge your branch into `main` |



Saving in KiCad is \*\*not\*\* a commit, and a commit is \*\*not\*\* a push. Others see your work only after you push it.



\## How the repo is organized



```

├── README.md

├── .gitignore

├── .gitattributes

├── lib/

│   ├── team.kicad\_sym      # symbols

│   ├── team.pretty/        # footprints

│   └── 3dmodels/           # STEP files

├── docs/

│   └── interfaces.md       # connectors and pinouts between boards

└── boards/

&#x20;   └── <board-name>/       # one KiCad project per board

```



Use lowercase names with hyphens, such as `motor-driver`.



| Board | Owner |

|---|---|

| `<board-name>` | `<name>` |



\## First-time setup



1\. Create a GitHub account and ask to be added to the repo.

2\. Install KiCad (version above) and GitHub Desktop, then sign in.

3\. In GitHub Desktop: \*\*File → Clone repository\*\*. Choose a folder that isn't cloud-synced. On Windows, check that `Documents` isn't synced by OneDrive.

4\. Open a board by double-clicking its `.kicad\_pro` file.



\### Starting a new board



1\. Create a branch (see below).

2\. In KiCad, create the project in `boards/<board-name>/`. Make sure there's no extra nested folder.

3\. Add the team library (next section).

4\. Add your board to the table above.



\## The central library



\### Adding it to a board



This is done once per board. The project must be open.



1\. \*\*Preferences → Manage Symbol Libraries → Project Specific Libraries\*\*. Add a row with nickname `team` and path `${KIPRJMOD}/../../lib/team.kicad\_sym`

2\. \*\*Preferences → Manage Footprint Libraries → Project Specific Libraries\*\*. Add a row with nickname `team` and path `${KIPRJMOD}/../../lib/team.pretty`

3\. Commit the `sym-lib-table` and `fp-lib-table` files that appear in your board folder.



`${KIPRJMOD}` means "the folder of this project", so the path works on every computer. Never type a path starting with `C:/Users/...`.



For 3D models, put the file in `lib/3dmodels/` and set the path in the footprint properties to `${KIPRJMOD}/../../lib/3dmodels/<file>.step`



\### Adding a new part



Library parts go straight to `main`, so everyone can use them.



1\. Save, close KiCad and commit your board work on your branch.

2\. Switch to `main`, then \*\*Fetch origin\*\* and \*\*Pull origin\*\*.

3\. Open KiCad and create the part in the `team` library (Symbol Editor, Footprint Editor).

4\. Check pin numbers and footprint dimensions against the datasheet.

5\. Close KiCad. Commit \*\*only files in `lib/`\*\*, with a message like `lib: add AP64351 buck regulator`. Then \*\*Push origin\*\*.

6\. Switch back to your branch and choose \*\*Branch → Update from main\*\*.



If you already created the part while on your branch: commit your board files only, switch to `main` choosing \*\*Bring my changes\*\*, pull, then continue from step 5. If GitHub Desktop refuses or reports a conflict, ask for help.



\### Changing an existing part



\- Don't change the pins or pads of a part someone may be using. Add a new part with a different name.

\- Placed parts are copied into each design, so library edits don't change finished boards. They do if someone runs \*\*Update symbols / footprints from library\*\*, so check what will change before doing that.



\## Working on your board



\### Starting a new task



1\. Switch to `main`, then \*\*Fetch origin\*\* and \*\*Pull origin\*\*.

2\. \*\*Current branch → New branch\*\*, based on `main`. Name it `<board>/<task>`, for example `power/input-protection`.

3\. Click \*\*Publish branch\*\*.



\### Every work session



1\. With KiCad closed: \*\*Fetch origin\*\*, then \*\*Branch → Update from main\*\*. This brings in new library parts without undoing your work.

2\. Open KiCad and work. Save often.

3\. Commit whenever you finish a logical step. Check the list of changed files, write what you did (`power: route feedback loop`) and click \*\*Commit\*\*.

4\. \*\*Push origin\*\* before you leave. It's also your backup.



\### Opening a pull request



1\. Run \*\*ERC\*\* on the schematic and \*\*DRC\*\* on the PCB. Fix the errors or explain them in the PR.

2\. Export the schematic as PDF. Take screenshots of the layout and 3D view.

3\. Commit, \*\*Update from main\*\*, then push.

4\. \*\*Branch → Create pull request\*\*. GitHub opens in your browser.

5\. Describe what changed and why, attach the PDF and screenshots, and pick a reviewer.

6\. The reviewer checks it, opening your branch in KiCad if needed. Make any fixes on the same branch and push; the PR updates by itself.

7\. After approval, click \*\*Merge pull request\*\*, then delete the branch.



If you changed a connector, update `docs/interfaces.md` and get the owner of the other board to approve.



\## Releasing a board for fabrication



1\. Put the version (`v1.0`) in the schematic title block and on the silkscreen.

2\. Merge the final work into `main` through a pull request.

3\. Switch to `main`, pull, and run ERC and DRC once more.

4\. Export Gerbers and drill files (\*\*File → Fabrication Outputs\*\*), the BOM (from the schematic editor) and, if needed for assembly, the component placement file. Put them in `boards/<board>/fab/`, then zip them.

5\. Check the Gerbers in the KiCad Gerber Viewer.

6\. On GitHub: \*\*Releases → Draft a new release\*\*. Create a tag named `<board>-v1.0`, target `main`, attach the zip, add notes and publish.



Never move or reuse a tag. A fix after ordering becomes `v1.1`.



To look at an old version, download \*\*Source code (zip)\*\* from its release page and open it in a separate folder.



\## When something goes wrong



\- \*\*Conflict:\*\* stop, click \*\*Abort merge\*\* and ask for help. Don't edit KiCad files by hand.

\- \*\*Missing library warning:\*\* check the two library tables and that the folder structure is unchanged.

\- \*\*Unwanted changes, not committed:\*\* right-click the file → \*\*Discard changes\*\*. Be careful, as this removes your edits.

\- \*\*Bad commit:\*\* in \*\*History\*\*, right-click it → \*\*Revert changes in commit\*\*.

\- \*\*Files changed that you didn't edit:\*\* KiCad sometimes rewrites project files. Don't commit changes outside your task.

\- \*\*Unsure:\*\* ask before clicking. Committed work is very hard to lose; uncommitted work is easy to lose.



\## Repo settings (for whoever creates the repo)



`.gitignore`:



```gitignore

\*.kicad\_prl

fp-info-cache

\*-backups/

\_autosave-\*

\*.lck

\*.bak

boards/\*/fab/

```



`.gitattributes`:



```gitattributes

\* text=auto

```



Don't require pull requests on `main` in the GitHub settings, or library commits will be blocked.

