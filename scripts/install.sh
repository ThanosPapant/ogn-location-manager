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

BIN_TARGET="$BIN_DIR/ogn-location-manager"
UNINSTALL_TARGET="$LIB_DIR/uninstall.sh"

BIN_TMP="$(mktemp "$BIN_DIR/.ogn-location-manager.XXXXXX")"
UNINSTALL_TMP="$(mktemp "$LIB_DIR/.uninstall.XXXXXX")"
BIN_BACKUP="$(mktemp "$BIN_DIR/.ogn-location-manager.backup.XXXXXX")"
UNINSTALL_BACKUP="$(mktemp "$LIB_DIR/.uninstall.backup.XXXXXX")"

HAD_BIN=0
HAD_UNINSTALL=0
BIN_REPLACED=0
UNINSTALL_REPLACED=0

if [[ -e "$BIN_TARGET" ]]; then
    cp -p "$BIN_TARGET" "$BIN_BACKUP"
    HAD_BIN=1
fi

if [[ -e "$UNINSTALL_TARGET" ]]; then
    cp -p "$UNINSTALL_TARGET" "$UNINSTALL_BACKUP"
    HAD_UNINSTALL=1
fi

cleanup() {
    STATUS=$?
    trap - EXIT

    if [[ "$STATUS" -ne 0 ]]; then
        echo "Installation failed. Restoring previous files..."

        if [[ "$BIN_REPLACED" -eq 1 ]]; then
            if [[ "$HAD_BIN" -eq 1 ]]; then
                mv -f "$BIN_BACKUP" "$BIN_TARGET"
            else
                rm -f "$BIN_TARGET"
            fi
        fi

        if [[ "$UNINSTALL_REPLACED" -eq 1 ]]; then
            if [[ "$HAD_UNINSTALL" -eq 1 ]]; then
                mv -f "$UNINSTALL_BACKUP" "$UNINSTALL_TARGET"
            else
                rm -f "$UNINSTALL_TARGET"
            fi
        fi
    fi

    rm -f "$BIN_TMP" "$UNINSTALL_TMP"
    rm -f "$BIN_BACKUP" "$UNINSTALL_BACKUP"
    exit "$STATUS"
}

trap cleanup EXIT

install -m 0755 "$SOURCE" "$BIN_TMP"
install -m 0755 "$SCRIPT_DIR/scripts/uninstall.sh" "$UNINSTALL_TMP"

mv -f "$BIN_TMP" "$BIN_TARGET"
BIN_REPLACED=1

mv -f "$UNINSTALL_TMP" "$UNINSTALL_TARGET"
UNINSTALL_REPLACED=1

echo
echo "OGN Location Manager installed successfully."
echo "Executable: $BIN_TARGET"
echo "Uninstaller: $UNINSTALL_TARGET"
echo
echo "No OGN or FlightLGo configuration was changed."
echo "No services were started, stopped or restarted."
