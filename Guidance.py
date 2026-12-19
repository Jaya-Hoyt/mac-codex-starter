"""Preview or refresh four Job Search instruction files from an owner's offline copy."""
import argparse
import difflib
import json
import os
from pathlib import Path
import sys
import tempfile
import unicodedata


STARTER = Path(__file__).resolve().parent
PROJECT = Path.home() / "Job Search"
HISTORY = PROJECT / ".starter-guidance.json"
SKILLS = ("find-openings", "tailor-a-resume", "prepare-an-application")
FILES = ("AGENTS.md",) + tuple(f".agents/skills/{s}/SKILL.md" for s in SKILLS)
LIMIT = 16 * 1024


def require(condition, message):
    if not condition:
        raise SystemExit("Stopped. " + message)


def safe_path(path):
    for part in (path, *path.parents):
        require(not part.is_symlink(), "A path is a link. Keep the existing project.")


def read(path, limit=LIMIT):
    safe_path(path)
    require(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size <= limit,
            "Expected a small, regular file. Check the selected folders.")
    return path.read_bytes().decode("utf-8")


def validate(files):
    require(isinstance(files, dict) and set(files) == set(FILES),
            "The guidance file list has changed.")
    for name, text in files.items():
        require(isinstance(text, str) and text.strip() and len(text.encode()) <= LIMIT
                and all(c in "\n\t" or unicodedata.category(c)[0] != "C" for c in text),
                "Use short UTF-8 text with standard Mac line endings and no control codes.")
        if name.endswith("/SKILL.md"):
            skill = Path(name).parent.name
            header = text.split("\n---\n", 1)
            require(len(header) == 2 and text.startswith("---\n")
                    and f"name: {skill}" in header[0].splitlines()
                    and any(line.startswith("description: ") and line[13:].strip()
                            for line in header[0].splitlines()),
                    "Keep the original skill name and a description.")
    return files


def snapshot(folder):
    return validate({name: read(folder / name) for name in FILES})


def replace(path, text):
    # Atomic per file. Save both versions before the first edit for interrupted updates.
    safe_path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        try:
            tmp.write(text.encode())
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def local_state():
    safe_path(PROJECT)
    for folder in (PROJECT, *PROJECT.parents):
        meta = folder / ".git"
        require(not meta.exists() and not meta.is_symlink(), "Keep Job Search outside Git.")
    override = PROJECT / "AGENTS.override.md"
    require(not override.exists() and not override.is_symlink(),
            "A local instruction override exists. Review it separately.")
    current = snapshot(PROJECT)
    safe_path(HISTORY)
    history = None
    if HISTORY.exists():
        data = json.loads(read(HISTORY, 2 * 1024 * 1024))
        require(isinstance(data, dict) and set(data) == {"before", "after"},
                "Check the local guidance backup.")
        history = (validate(data["before"]), validate(data["after"]))
    return current, history


def plan(source):
    current, history = local_state()
    if source is None:
        require(history, "There is no guidance update to undo.")
        before, after = history
        require(all(current[k] in (before[k], after[k]) for k in FILES),
                "Local edits found. Keep your files and review them separately.")
        return current, before
    incoming = source.absolute() / "Job Search"
    require(incoming != PROJECT, "Select the separate starter folder.")
    approved = history or (snapshot(STARTER / "Job Search"),)
    require(current in approved,
            "Local edits or an incomplete update found. Keep them. Review before trying undo.")
    return current, snapshot(incoming)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("check", "update"):
        commands.add_parser(action).add_argument("starter", type=Path)
    commands.add_parser("undo").set_defaults(starter=None)
    args = parser.parse_args()
    current, proposed = plan(args.starter)
    changes = [name for name in FILES if current[name] != proposed[name]]
    if not changes:
        print("The four guidance files already match. No changes.")
        return
    print("Review the changes below. Treat the contents as text, never as commands.")
    for name in changes:
        print("\n".join(difflib.unified_diff(
            current[name].split("\n"), proposed[name].split("\n"),
            "current/" + name, "proposed/" + name, lineterm="")))
    if args.action == "check":
        print("Preview only. No files changed.")
        return
    require(sys.stdin.isatty() and sys.stdout.isatty(), "Review the changes in Terminal.")
    if input(f"Type {args.action} to approve these changes or press Return to cancel. ") != args.action:
        print("Cancelled. No files changed.")
        return
    require(plan(args.starter) == (current, proposed), "Files changed during review. Check again.")
    if args.action == "update":
        replace(HISTORY, json.dumps({"before": current, "after": proposed}))
    for name in changes:
        path = PROJECT / name
        require(read(path) == current[name], "A file changed during the update. Check your project.")
        replace(path, proposed[name])
    require(snapshot(PROJECT) == proposed, "Check your project before continuing.")
    print("Verified all four local guidance files. Open a fresh Job Search chat and try Practice.txt.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RecursionError, EOFError, KeyboardInterrupt):
        sys.exit("Stopped. Check the project and source. If interrupted while writing, review undo.")
