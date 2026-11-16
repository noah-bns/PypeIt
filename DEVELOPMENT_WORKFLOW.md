# Local PypeIt Development Workflow

## Version history

- v1, 2026-11-16: Documented how to edit and test the local BADSKYSUB
  prototype in its isolated checkout and Python environment.
- v2, 2026-11-16: Clarified local-only Git behavior, commit identity, and
  remote/push visibility.

## What the two folders are

- `C:\Users\noah.bensoussan\GTC\PypeIt-dev` is a separate Git checkout of
  PypeIt. This is the source tree to edit. It is on the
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

## Are these changes visible on GitHub?

This checkout is a **local clone**, not a GitHub fork. Its `origin` remote
points to the upstream `pypeit/PypeIt` repository. The
`badskysub-no-sky-extraction` branch currently has no remote tracking branch,
and the changes shown by `git status` are local working-tree changes. No
push has been made.

As long as you do not push, these edits and any commits you create remain in
the local checkout and are not published to GitHub. A `git commit` records
the change in this local repository; it does not send it to GitHub. The
checkout has your Git author name configured and an author email configured,
but that identity is only recorded in a commit and is not published unless
the commit is pushed.

The configured `origin` is the upstream PypeIt repository, not a personal
fork. Do not push to `origin` if you want to keep the work local. If you
decide to publish later, first create a personal GitHub fork, add it as a
separate remote, and intentionally push your feature branch to that fork.

This describes GitHub visibility only: files saved in this folder may still
be accessible to other accounts or software that can access this computer,
or to any backup or folder-sync service configured for it.

To re-check the local/remote state:

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' status --short --branch
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' branch -vv
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' remote -v
```

## Procedure for making a change

### 1. Check the checkout before editing

In PowerShell:

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' status --short --branch
```

Confirm the branch is `badskysub-no-sky-extraction`. Review any existing
changes before editing; do not discard or overwrite changes you want to keep.

### 2. Edit the source in `PypeIt-dev`

Edit the relevant files under
`C:\Users\noah.bensoussan\GTC\PypeIt-dev`, such as `pypeit\extraction.py`
or `pypeit\par\pypeitpar.py`. Do not edit the installed package under a
`site-packages` directory.

For behavior changes, add or update a focused test under `pypeit\tests`.
Keep the prototype's opt-in default (`extract_badskysub = False`) unless you
are intentionally testing the enabled behavior.

### 3. Verify that the development environment imports this checkout

Use the environment's Python explicitly; activation is optional:

```powershell
& 'C:\Users\noah.bensoussan\GTC\.PypeIt-dev-venv\Scripts\python.exe' -c "import sys, pypeit; print(sys.executable); print(pypeit.__file__)"
```

The executable should be under `.PypeIt-dev-venv`, and `pypeit.__file__`
should point inside `PypeIt-dev\pypeit`. If it points somewhere else, stop
before testing so you do not accidentally test the other PypeIt installation.

### 4. Run the focused tests

For the current BADSKYSUB behavior and parameter parsing, run:

```powershell
Set-Location 'C:\Users\noah.bensoussan\GTC\PypeIt-dev'
& 'C:\Users\noah.bensoussan\GTC\.PypeIt-dev-venv\Scripts\python.exe' -m pytest pypeit\tests\test_badskysub_extraction.py pypeit\tests\test_pypeitpar.py -q
```

When changing another area, run its most relevant test(s) as well. If a
focused test fails, fix or understand the failure before relying on the
change.

### 5. Review the changes

```powershell
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' diff --check
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' status --short
git -C 'C:\Users\noah.bensoussan\GTC\PypeIt-dev' diff
```

Review the diff to confirm it contains only the intended changes. `git diff`
does not show new untracked files, so check `git status` and open those files
separately. Do not commit unless you decide the change is ready and want a
commit.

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
