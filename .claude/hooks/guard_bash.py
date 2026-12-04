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

# Tình huống 1: lệnh nguy hiểm → DENY
if re.search(r"rm\s+-rf\s+/", cmd):
    reply("deny", "Không được xóa đệ quy từ thư mục gốc.")

# Tình huống 2: lệnh chứa secret → REDACT (sửa lệnh rồi cho chạy)
if "sk_live_" in cmd:
    new_input = dict(tool_input)         # copy TOÀN BỘ input để giữ các trường khác
    new_input["command"] = re.sub(r"sk_live_\w+", "$STRIPE_KEY", cmd)
    reply("allow", "Đã thay secret bằng biến môi trường.", new_input)

# Tình huống 3: push lên git → ASK (để người dùng quyết định)
if cmd.startswith("git push"):
    reply("ask", "Push lên remote, cần bạn xác nhận.")

sys.exit(0)  # không in gì → hook không can thiệp, Claude Code xử lý như bình thường