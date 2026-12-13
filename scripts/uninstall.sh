#!/bin/bash
set -Eeuo pipefail

PREFIX="${PREFIX:-/usr/local}"
DESTDIR="${DESTDIR:-}"

if [[ "$PREFIX" != /* ]]; then
    echo "ERROR: PREFIX must be an absolute path."
    exit 1
fi

if [[ -z "$DESTDIR" && "$EUID" -ne 0 ]]; then
    echo "Please run with sudo."
    exit 1
fi

BIN="$DESTDIR$PREFIX/bin/ogn-location-manager"
LIB_DIR="$DESTDIR$PREFIX/lib/ogn-location-manager"
UNINSTALLER="$LIB_DIR/uninstall.sh"

if [[ ! -e "$BIN" && ! -e "$UNINSTALLER" ]]; then
    echo "OGN Location Manager does not appear to be installed."
    exit 0
fi

echo "Removing OGN Location Manager application files..."

rm -f -- "$BIN"
rm -f -- "$UNINSTALLER"

# Remove the directory only if it is empty.
rmdir "$LIB_DIR" 2>/dev/null || true

echo
echo "OGN Location Manager has been uninstalled."
echo
echo "Existing OGN configuration files were not changed."
echo "Existing FlightLGo configuration files were not changed."
echo "OGN and FlightLGo services were not touched."
echo "Configuration backups were not deleted."
