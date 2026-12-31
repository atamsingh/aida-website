#!/usr/bin/env python3
"""Brings this copy of the site up to date with GitHub before the weekly post.

Prints "OK: ..." when it is safe to carry on, or "STOP: <reason>" (exit code 1) when a
person has to look. It never pushes, never force-updates and never discards local work.
If a merge cannot be finished cleanly, it is undone and the folder is left as it was.

Conflicts are settled automatically only in files that build.py generates, because the
rebuild writes those again from the sources.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERATED = re.compile(r"^(sitemap\.xml|lastmod\.json|llms\.txt|(?!posts/|partials/|tools/).*\bindex\.(html|md))$")


def run(*cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)


def out(*args):
    r = run("git", *args)
    if r.returncode:
        stop(f"git {args[0]} failed: {(r.stderr or r.stdout).strip()[-300:]}")
    return r.stdout.strip()


def stop(reason):
    print(f"STOP: {reason}")
    sys.exit(1)


def undo(reason):
    run("git", "add", "-A")  # so files the rebuild touched are restored too
    r = run("git", "merge", "--abort")
    stop(reason + ("; the merge was undone" if r.returncode == 0 else "; THE MERGE COULD NOT BE UNDONE"))


def done(message):
    waiting = out("log", "--no-merges", "--format=%s", "origin/main..HEAD").splitlines()
    print(f"OK: {message}")
    if waiting:
        print(f"WAITING: {len(waiting)} local commit(s) not on GitHub: " + "; ".join(waiting))
    sys.exit(0)


if run("git", "remote", "get-url", "origin").returncode:
    print("OK: no remote named origin, nothing to sync")
    sys.exit(0)
if out("branch", "--show-current") != "main":
    stop("the project is not on the main branch")
if out("status", "--porcelain"):
    stop("the project has uncommitted changes")
out("fetch", "origin", "main")

ahead, behind = map(int, out("rev-list", "--left-right", "--count", "HEAD...origin/main").split())
if not behind:
    done("already up to date with GitHub")
if not ahead:
    out("merge", "--ff-only", "origin/main")
    done(f"brought in {behind} commit(s) from GitHub")

merge = run("git", "merge", "--no-ff", "--no-commit", "origin/main")
conflicts = out("diff", "--name-only", "--diff-filter=U").splitlines()
if merge.returncode and not conflicts:
    undo("the merge failed: " + (merge.stderr or merge.stdout).strip()[-300:])
by_hand = [f for f in conflicts if not GENERATED.match(f)]
if by_hand:
    undo("GitHub and this Mac both changed " + ", ".join(by_hand))
for f in conflicts:
    if run("git", "checkout", "--theirs", "--", f).returncode:
        undo(f"could not settle the conflict in {f}")
for cmd in (["build.py"], ["tools/check_site.py"]):
    r = run(sys.executable, *cmd)
    if r.returncode:
        undo(f"{cmd[0]} failed after the merge: {(r.stderr or r.stdout).strip()[-300:]}")
run("git", "add", "-A")
r = run("git", "commit", "-m", "Merge origin/main before the weekly post")
if r.returncode:
    undo("could not commit the merge: " + (r.stderr or r.stdout).strip()[-300:])
done(f"merged {behind} commit(s) from GitHub and rebuilt the site")
