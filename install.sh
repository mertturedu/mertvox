#!/bin/sh
# Installs MertVox on macOS and Linux:  curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
# What it does: 1) gets uv (https://docs.astral.sh/uv) if it is missing  2) installs the command "mertvox" with its own Python and the PyTorch
# that fits this computer  3) looks for problems. It needs no administrator rights. To remove everything: uv tool uninstall mertvox
set -eu
SOURCE="${MERTVOX_SOURCE:-https://github.com/mertturedu/mertvox/archive/refs/heads/main.zip}"

say() { printf '\n\033[38;5;141m●\033[0m \033[1m%s\033[0m\n' "$1"; }
stop() { printf '\n\033[31m✗\033[0m %s\n' "$1" >&2; exit 1; }

case "$(uname -s)-$(uname -m)" in
    Darwin-arm64 | Linux-x86_64 | Linux-aarch64 | Linux-arm64) ;;
    Darwin-x86_64) stop "MertVox needs a Mac with an Apple chip (M1 or newer): there is no PyTorch 2.9.1 for Intel Macs." ;;
    *) stop "This computer ($(uname -s), $(uname -m)) is not supported. On Windows use install.ps1, see the README." ;;
esac

say "1 of 3  uv, the installer for Python programs"
BEFORE="$PATH"
export PATH="$HOME/.local/bin:$PATH"
if command -v uv > /dev/null 2>&1; then
    echo "  already here: $(uv --version)"
else
    curl -LsSf https://astral.sh/uv/install.sh | sh || stop "uv could not be installed. Look at https://docs.astral.sh/uv/getting-started/installation and try again."
fi

say "2 of 3  MertVox, Python 3.12 and PyTorch (0.5-4 GB, a few minutes)"
SKIP="$(mktemp)"
trap 'rm -f "$SKIP"' EXIT
# VoxCPM asks for these, but only for its web page, its training and its noise filter. MertVox uses none of them.
printf '%s\n' addict argbind datasets funasr gradio inflect matplotlib modelscope simplejson sortedcontainers spaces torchcodec wetext > "$SKIP"
uv tool install --force --python 3.12 --torch-backend auto --excludes "$SKIP" --refresh-package mertvox "$SOURCE" \
    || stop "The installation did not finish. Run the same line again: finished parts are kept. If it stops again: https://github.com/mertturedu/mertvox/issues"
# With the PATH from before: uv only adds its folder to the settings of the shell if it is not there yet
UV="$(command -v uv)"
PATH="$BEFORE" "$UV" tool update-shell || true
export PATH="$(uv tool dir --bin):$PATH"

say "3 of 3  A look at this computer"
mertvox doctor || true

say "Done. Open a new terminal window and type:  mertvox"
echo "  The first start helps you to log in to Hugging Face and downloads the voice model (5.1 GB, once)."
