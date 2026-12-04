# 1. Logic TRUOC: lay diff cac file da staged
$diff = git diff --cached | Out-String
if ([string]::IsNullOrWhiteSpace($diff)) {
    Write-Host "Khong co thay doi nao de review."
    exit 0
}

# Schema JSON
$schema = @{
    type = "object"
    properties = @{
        severity = @{ type = "string"; enum = @("ok", "warning", "critical") }
        issues   = @{ type = "array"; items = @{ type = "string" } }
    }
    required = @("severity", "issues")
} | ConvertTo-Json -Depth 5 -Compress

# 2. Goi Claude headless
$raw = $diff | claude -p "Review doan diff nay. Tim bug, loi bao mat, code thua." `
    --output-format json `
    --json-schema $schema

# 3. Logic SAU: doc ket qua bang ConvertFrom-Json (khong can jq)
$result = ($raw | Out-String) | ConvertFrom-Json
$output = $result.structured_output

foreach ($issue in $output.issues) { Write-Host "- $issue" }

if ($output.severity -eq "critical") {
    Write-Host "Co loi nghiem trong, chan commit." -ForegroundColor Red
    exit 1
}
Write-Host "Review xong: $($output.severity)" -ForegroundColor Green