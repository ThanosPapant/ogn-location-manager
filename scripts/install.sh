#!/bin/bash
set -Eeuo pipefail

PREFIX="${PREFIX:-/usr/local}"
DESTDIR="${DESTDIR:-}"

if [[ "$PREFIX" != /* ]]; then
    echo "ERROR: PREFIX must be an absolute path."
    exit 1
fi

if [[ -z "$DESTDIR" && "$EUID" -ne 0 ]]; then
    echo "Please run with sudo: sudo ./scripts/install.sh"
    exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: Python 3 is required."
    exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE="$SCRIPT_DIR/ogn-location-manager"

if [[ ! -f "$SOURCE" ]]; then
    echo "ERROR: OGN Location Manager executable not found."
    exit 1
fi

BIN_DIR="$DESTDIR$PREFIX/bin"
LIB_DIR="$DESTDIR$PREFIX/lib/ogn-location-manager"

mkdir -p "$BIN_DIR" "$LIB_DIR"

BIN_TMP="$(mktemp "$BIN_DIR/.ogn-location-manager.XXXXXX")"
UNINSTALL_TMP="$(mktemp "$LIB_DIR/.uninstall.XXXXXX")"

cleanup() {
    rm -f "$BIN_TMP" "$UNINSTALL_TMP"
}
trap cleanup EXIT

install -m 0755 "$SOURCE" "$BIN_TMP"
install -m 0755 "$SCRIPT_DIR/scripts/uninstall.sh" "$UNINSTALL_TMP"

mv -f "$BIN_TMP" "$BIN_DIR/ogn-location-manager"
mv -f "$UNINSTALL_TMP" "$LIB_DIR/uninstall.sh"

echo
echo "OGN Location Manager installed successfully."
echo "Executable: $BIN_DIR/ogn-location-manager"
echo "Uninstaller: $LIB_DIR/uninstall.sh"
echo
echo "No OGN or FlightLGo configuration was changed."
echo "No services were started, stopped or restarted."
