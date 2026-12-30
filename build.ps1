$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python -m PyInstaller --clean --noconfirm --onefile --windowed --icon quest.ico --add-data "quest.ico;." --name QuestZ app.py
if ($LASTEXITCODE -ne 0) { throw "Falha no build" }
