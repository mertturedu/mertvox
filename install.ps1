# Installs MertVox on Windows, in PowerShell:  irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
# What it does: 1) gets uv (https://docs.astral.sh/uv) if it is missing  2) installs the command "mertvox" with its own Python and the PyTorch
# that fits this computer  3) looks for problems. It needs no administrator rights. To remove everything: uv tool uninstall mertvox
& {
    $ErrorActionPreference = "Stop"
    $source = if ($env:MERTVOX_SOURCE) { $env:MERTVOX_SOURCE } else { "https://github.com/mertturedu/mertvox/archive/refs/heads/main.zip" }
    function Say($text) { Write-Host ""; Write-Host "* $text" -ForegroundColor Magenta }

    if ($env:PROCESSOR_ARCHITECTURE -ne "AMD64") { Write-Host "MertVox needs Windows on an Intel or AMD processor (64 bit): there is no PyTorch 2.9.1 for this one." -ForegroundColor Red; return }

    Say "1 of 3  uv, the installer for Python programs"
    $before = $env:Path
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
    if (Get-Command uv -ErrorAction SilentlyContinue) { Write-Host "  already here: $(uv --version)" }
    else { powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex" }

    Say "2 of 3  MertVox, Python 3.12 and PyTorch (0.5-4 GB, a few minutes)"
    # VoxCPM asks for these, but only for its web page, its training and its noise filter. MertVox uses none of them.
    $skip = New-TemporaryFile
    "addict argbind datasets funasr gradio inflect matplotlib modelscope simplejson sortedcontainers spaces torchcodec wetext" -split " " | Set-Content -Encoding ascii $skip
    $ErrorActionPreference = "Continue" # uv writes its progress to the error stream
    uv tool install --force --python 3.12 --torch-backend auto --excludes "$skip" --refresh-package mertvox $source
    $worked = $LASTEXITCODE -eq 0
    Remove-Item $skip
    if (-not $worked) { Write-Host "The installation did not finish. Run the same line again: finished parts are kept. If it stops again: https://github.com/mertturedu/mertvox/issues" -ForegroundColor Red; return }
    # With the path from before: uv only adds its folder to the settings of Windows if it is not there yet
    $uv = (Get-Command uv).Source
    $now = $env:Path; $env:Path = $before; & $uv tool update-shell; $env:Path = "$(& $uv tool dir --bin);$now"

    Say "3 of 3  A look at this computer"
    mertvox doctor

    Say "Done. Open a new terminal window and type:  mertvox"
    Write-Host "  The first start helps you to log in to Hugging Face and downloads the voice model (5.2 GB, once)."
}
