Param(
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

Start-Process -FilePath $Python -ArgumentList "app.py" -WorkingDirectory $projectRoot
Start-Process "http://127.0.0.1:5000"