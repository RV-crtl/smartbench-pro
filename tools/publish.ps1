$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
function Git-Run { & git @args; if ($LASTEXITCODE -ne 0) { throw "Git command failed: $args" } }
if ((git branch --show-current) -ne 'main') { throw 'Run this in the main branch cloned from the supplied bundle.' }
if (git status --porcelain) { throw 'Working tree must be clean.' }
if (!(git config user.name) -or !(git config user.email)) { throw 'Set git config user.name and user.email first.' }
if ((git remote) -contains 'origin') { Git-Run remote set-url origin https://github.com/RV-crtl/smartbench-pro.git } else { Git-Run remote add origin https://github.com/RV-crtl/smartbench-pro.git }
Git-Run fetch origin main
Git-Run merge --allow-unrelated-histories --no-edit origin/main
Git-Run push -u origin main
Git-Run push origin --tags
Write-Host 'GitHub upload complete. Inspect https://github.com/RV-crtl/smartbench-pro/actions for actual native check results.'
