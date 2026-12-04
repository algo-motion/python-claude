import json, os, subprocess, sys
from pathlib import Path

# SessionStart hook (matcher "compact"): whatever is printed to stdout is added to Claude's
# context, so after a compaction Claude knows which files it was working on.

data = json.load(sys.stdin)              # {"hook_event_name": "SessionStart", "source": "compact", "transcript_path": "...", ...}
root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")

EDIT_TOOLS = {"Edit", "MultiEdit", "Write", "NotebookEdit"}
MAX_FILES = 20
MAX_STATUS_LINES = 30

def git(*args):
    """Run a git command in the project root; return its output, or "" on any failure."""
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True,
                                text=True, encoding="utf-8", timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout.rstrip() if result.returncode == 0 else ""

def relative(path):
    """Show a path relative to the project root when it lies inside it."""
    try:
        rel = os.path.relpath(path, root)
    except ValueError:                   # different drive on Windows
        return path
    return path if rel.startswith("..") else rel.replace("\\", "/")

def edited_files(transcript_path):
    """Return the files changed by Edit/Write tools in the transcript, most recent last."""
    try:
        lines = Path(transcript_path).read_text(encoding="utf-8").splitlines()
    except (OSError, TypeError):
        return []
    files = {}                           # dict keeps insertion order → acts as an ordered set
    for line in lines:
        try:
            message = json.loads(line).get("message")
        except (json.JSONDecodeError, AttributeError):
            continue
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, list):
            continue
        for block in content:
            if not (isinstance(block, dict) and block.get("type") == "tool_use"
                    and block.get("name") in EDIT_TOOLS):
                continue
            tool_input = block.get("input") or {}
            path = tool_input.get("file_path") or tool_input.get("notebook_path")
            if path:
                files.pop(path, None)    # move to the end so the order reflects the last edit
                files[path] = None
    return [relative(p) for p in files][-MAX_FILES:]

sections = ["# Working context restored after compaction"]

branch = git("branch", "--show-current")
if branch:
    sections.append(f"Git branch: {branch}")

edited = edited_files(data.get("transcript_path"))
if edited:
    sections.append("Files edited in this session (most recent last):\n"
                    + "\n".join(f"- {p}" for p in edited))

status = git("status", "--short").splitlines()
if status:
    extra = len(status) - MAX_STATUS_LINES
    lines = status[:MAX_STATUS_LINES] + ([f"... and {extra} more"] if extra > 0 else [])
    sections.append("Uncommitted changes (git status --short):\n" + "\n".join(lines))

commits = git("log", "--oneline", "-5")
if commits:
    sections.append("Recent commits:\n" + commits)

sections.append("Re-read these files before editing them again; their contents are no longer "
                "in context.")

sys.stdout.buffer.write(("\n\n".join(sections) + "\n").encode("utf-8"))  # UTF-8 even on a cp1252 console
sys.exit(0)
