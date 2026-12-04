import json, re, sys

data = json.load(sys.stdin)              # {"tool_name": "Bash", "tool_input": {"command": "...", ...}, ...}
tool_input = data["tool_input"]
cmd = tool_input.get("command", "")

def reply(decision, reason, updated=None):
    out = {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason}}
    if updated is not None:
        out["hookSpecificOutput"]["updatedInput"] = updated
    print(json.dumps(out))
    sys.exit(0)

# Case 1: dangerous command → DENY
if re.search(r"rm\s+-rf\s+/", cmd):
    reply("deny", "Recursive deletion from the root directory is not allowed.")

# Case 2: command contains a secret → REDACT (rewrite the command, then allow it)
if "sk_live_" in cmd:
    new_input = dict(tool_input)         # copy the WHOLE input to keep the other fields
    new_input["command"] = re.sub(r"sk_live_\w+", "$STRIPE_KEY", cmd)
    reply("allow", "Replaced the secret with an environment variable.", new_input)

# Case 3: git push → ASK (let the user decide)
if cmd.startswith("git push"):
    reply("ask", "Pushing to a remote needs your confirmation.")

sys.exit(0)  # no output → the hook does not intervene, Claude Code proceeds as usual