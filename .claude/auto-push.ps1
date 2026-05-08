$ErrorActionPreference = "SilentlyContinue"

$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH", "User")

Set-Location "C:\Users\hugor\Desktop\Testes Claude"

git add app.py requirements.txt README.md CLAUDE.md .gitignore 2>$null

$status = git diff --cached --name-only 2>$null
if (-not $status) { exit 0 }

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm"
git commit -m "auto: $timestamp" 2>$null
git push origin master 2>$null
