$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$venvPython = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
$runtimePython = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
if (Test-Path -LiteralPath $venvPython) {
    $interpreter = $venvPython
} elseif ((Test-Path -LiteralPath $runtimePython) -and (Test-Path -LiteralPath '.packages/streamlit')) {
    $interpreter = $runtimePython
    $env:PYTHONPATH = (Resolve-Path '.packages').Path
} else {
    $interpreter = (Get-Command python -ErrorAction Stop).Source
}
& $interpreter -m streamlit run dashboard/app.py --global.developmentMode false --server.address 127.0.0.1 --browser.gatherUsageStats false
exit $LASTEXITCODE
