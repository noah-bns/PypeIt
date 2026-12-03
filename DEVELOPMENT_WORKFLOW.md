# Local PypeIt Development Workflow

## Version history of this document

- v1, 2026-11-16: Documented how to edit and test the local BADSKYSUB
  prototype in its isolated checkout and Python environment.
- v2, 2026-11-16: Clarified local-only Git behavior, commit identity, and
  remote/push visibility.
- v3, 2026-11-16: Documented the personal fork, upstream remote, installation
  steps, and regular update/publish workflow.

## What the two folders are

- `C:\Users\noah.bensoussan\GTC\PypeIt-dev` is a separate Git checkout of
  PypeIt. This is the source tree to edit. Right now it is on the
  `badskysub-no-sky-extraction` branch, based on PypeIt 3.0.0.
- `C:\Users\noah.bensoussan\GTC\.PypeIt-dev-venv` is a Python virtual
  environment. It contains Python and the packages needed to run tests and
  PypeIt from that checkout.

PypeIt is still imported under the name `pypeit`. The environment has PypeIt
installed in editable mode, so it imports the code directly from
`PypeIt-dev`. Saving a source edit takes effect immediately when using this
environment; a reinstall is not needed for ordinary `.py` changes.

The GTC project's existing `.venv` is separate. Running Python from that
environment will continue to use its existing PypeIt installation, not the
prototype changes.

## Fork, remotes, and visibility

`PypeIt-dev` is its own Git repository nested inside the GTC folder; it is
separate from the outer GTC Git repository. The current remotes are:

- `origin`: `https://github.com/noah-bns/PypeIt.git` (a personal fork)
- `upstream`: `https://github.com/pypeit/PypeIt.git` (the original project)

For example, the `badskysub-no-sky-extraction` branch tracks
`origin/badskysub-no-sky-extraction`. The feature commit `edd2984` was pushed
to the personal fork. Therefore this branch is no longer only local. Whether
other people can view it depends on the visibility settings of the personal
fork. Pushing to `origin` publishes commits to your fork. Pushing to `upstream` would send them to the
original prothe if you had permission; do not push there.
 permitted
A `git commit` by itself only records work in this local checkout. `git push`
is the step that publishes it to a remote. The configured Git author name and
email are recorded in commits, but do not determine which remote receives
them.

The current status, branch tracking, and remote URLs can be checked with:

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' status --short --branch
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' branch -vv
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' remote -v
```

The outer GTC repository ignores the nested `PypeIt-dev` checkout and
`.PypeIt-dev-venv`. Use `git -C ...` with the PypeIt-dev path for its Git
operations; do not assume a Git command run at the GTC root operates on the
PypeIt checkout.

## Initial setup

These are the steps used to create the separate source checkout and virtual
environment. The personal fork must exist on GitHub before adding it as
`origin`. Run the following in PowerShell from the GTC folder when setting
up a fre (Done manually in gitHub)sh checkout:

```powershell
git clone --branch 3.0.0 --depth 1 https://github.com/pypeit/PypeIt.git .\PypeIt-dev
git -C .\PypeIt-dev switch -c badskysub-no-sky-extraction
git -C .\PypeIt-dev remote rename origin upstream
git -C .\PypeIt-dev remote add origin https://github.com/noah-bns/PypeIt.git
```

The initial clone is based on the PypeIt 3.0.0 tag. The original shallow
clone's remote can have a tag-only fetch refspec. If `git remote rename`
prints a warning about not updating a non-default fetch refspec, configure
`upstream` to fetch branch refs as well. This one-time configuration is
needed for `git fetch upstream` to refresh upstream branches:

```powershell
git -C .\PypeIt-dev config --unset-all remote.upstream.fetch
git -C .\PypeIt-dev config --add remote.upstream.fetch '+refs/heads/*:refs/remotes/upstream/*'
git -C .\PypeIt-dev fetch upstream
```

In the current checkout, the refspec was confirmed to be
`+refs/tags/3.0.0:refs/tags/3.0.0`; therefore, until the one-time
configuration above is applied, `git fetch upstream` will fetch the pinned
tag rather than regularly updating upstream branch refs.

Create the dedicated virtual environment and install this checkout in
editable mode with the test dependencies:

```powershell
& .\.venv\Scripts\python.exe -m venv .\.PypeIt-dev-venv
& .\.PypeIt-dev-venv\Scripts\python.exe -m pip install -e '.\PypeIt-dev[test]'
```

The commands above are for first-time setup or rebuilding the environment;
do not recreate the environment for ordinary source edits.

## Procedure for making a change

### 1. Check the environment and the checkout before editing

In PowerShell:
```powershell

deactivate #make sure to deactiavte the environment already used
 C:\Users\noah.bensoussan\GTC\.PypeIt-dev-venv\Scripts\Activate.ps1
``` # or eauivalent to actiavte the venv for modivficationsqva


should then see the working virtual environment (.PypeIt-dev-venv) in the Terminal.

Then check the editable library remote checkout:```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' status --short --branch
```

Confirm the branch is `badskysub-no-sky-extraction`. Review any existing
changes before editingthe one desired, for example ; do not discard or overwrite changes you want to keep.

### 2. Simple Procedure

Can also simply run`cd C:\Users\noah.bensoussan\GTC\PypeIt-dev
 ```
before any check:
`cd C:\Users\noah.bensoussan\GTC\PypeIt-dev
 ```
### 2. Edit the source in `PypeIt-dev`

Edit the relevant files under
git remote -v
git checkout branch-name # change branch, add -b to create one AND change to it
git branch # check branch

git status
git diff

g
`it add .C:\Users\noah.bensoussan\GTC\PypeIt-dev`, such as `pypeit\extraction.py`
git commit -m "Description"

git push -u origin badskysub-no-sky-extraction #only need to do it once to set the repo branch
#then simply:
git push
git pull

git fetch upstream # check official updates
or 
`pypeit\par\pypeitpar.py`. Do not edit the installed package under a
`sit3-packages` directory.

For behavior changes, add or update a focused test under `pypeit\tests`.
Keep the prototype's opt-in default (`extract_badskysub = False`) unless you
are intentionally testing the enabled behavior.

### 3. Verify that the development environment imports this checkout

Use the environment's Python explicitly; activation is optional:

```powershell
& 'C4\Users\noah.bensoussan\GTC\.PypeIt-dev-venv\Scripts\python.exe' -c "import sys, pypeit; print(sys.executable); print(pypeit.__file__)"
```

The executable should be under `.PypeIt-dev-venv`, and `pypeit.__file__`
should point inside `PypeIt-dev\pypeit`. If it points somewhere else, stop
before testing so you do not accidentally test the other PypeIt installation.

### 4. Run the focused tests

For the current BADSKYSUB behavior and parameter parsing, run:

```powershell
Set-5ocation 'C:\Users\noah.bensoussan\GTC\PypeIt-dev'
& 'C:\Users\noah.bensoussan\GTC\.PypeIt-dev-venv\Scripts\python.exe' -m pytest pypeit\tests\test_badskysub_extraction.py pypeit\tests\test_pypeitpar.py -q
```

When changing another area, run its most relevant test(s) as well. If a
focused test fails, fix or understand the failure before relying on the
change.

### 5. Review the changes

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' diff --check
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' status --short
git 6C 'C:\Users\noah.ben from any folder locationsoussan\GTC\PypeIt-dev' diff
```

Review the diff to confirm it contains only the intended changes. `git diff`
does not show new untracked files, so check `git status` and open those files
separately. The working tree should be clean before merging upstream changes.

### 6. Commit and publish to your fork

Stage only the files for this change, review what is staged, and commit when
you decide it is ready:

```p7wershell from any location
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' add <file1> <file2>
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' diff --cached
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' commit -m "Describe the change"
```

Because the feature branch tracks the same branch on `origin`, publish it to
your fork with:

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' push
```

For the first push of a newly created local branch, set up tracking explicitly:

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' push -u origin badskysub-no-sky-extraction
```

This push updates the branch on your fork; it does not merge the work into
PypeIt's upstream repository. Opening a pull request is a separate, explicit
step.

### 7. Fetch and integrate upstream updates

After correcting the `upstream` fetch refspec once, fetch updates regularly:

```powershell
git 8C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' fetch upstream
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' branch -r
```

`git fetch upstream` downloads upstream refs but does not change your current
branch or working files. `git pull` follows the current branch's configured
upstream (here, `origin/badskysub-no-sky-extraction`), so it updates from
your fork, not from PypeIt's `upstream`.

Before integrating upstream changes, make sure your working tree is clean,
identify the intended upstream branch from `git branch -r` or the project's
guidance, and then merge that branch explicitly:

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' switch badskysub-no-sky-extraction
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' merge upstream/<branch-name>
```

Replace `<branch-name>` with the intended branch, such as a release branch
when that is the appropriate base. Resolve conflicts carefully, rerun the
focused tests, review the result, and push to `origin` only when ready.

## When to reinstall

Do not reinstall PypeIt after ordinary source edits: editable mode already
uses the changed files. Reinstall only if you change dependency or package
metadata, or if the environment needs to be rebuilt:

```powershell
& 'C:\Users\noah.bensoussan\GTC\.PypeIt-dev-venv\Scripts\python.exe' -m pip install -e 'C:\Users\noah.bensoussan\GTC\PypeIt-dev[test]'
```

Keep using `.PypeIt-dev-venv` for prototype tests and reductions. Use the
GTC `.venv` when you want the existing GTC setup without the prototype
changes. No real GTC raw-data reduction has yet been validated with this
prototype.
