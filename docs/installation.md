# Installation and Removal

## Requirements

- Linux
- Python 3
- Bash
- An OGN receiver installation compatible with the supported discovery method
- Root privileges for installation and configuration changes

No third-party Python packages are required.

## Install from the project directory

Clone the repository or download its source files.

From the project directory, run:

    sudo ./scripts/install.sh

The installer places the application in:

    /usr/local/bin/ogn-location-manager

The uninstaller is placed in:

    /usr/local/lib/ogn-location-manager/uninstall.sh

## What the installer does

The installer:

1. Checks that Python 3 is available.
2. Checks that the application source exists.
3. Installs the application executable.
4. Installs the uninstaller.

The installer does not:

- Read or modify the active OGN receiver configuration.
- Modify FlightLGo configuration.
- Start, stop or restart systemd services.
- Change systemd service definitions.
- Install third-party Python packages.

## Start the application

Run:

    sudo ogn-location-manager

Root privileges are required because the application may need to update
system configuration files and restart services after explicit confirmation.

## Upgrade

To upgrade, obtain the newer project files and run:

    sudo ./scripts/install.sh

The installer replaces the application executable and uninstaller.
It does not modify receiver configuration or service state.

## Uninstall

Run:

    sudo /usr/local/lib/ogn-location-manager/uninstall.sh

Uninstallation removes only the application executable and its installed
uninstaller.

It does not remove:

- OGN receiver configuration files.
- FlightLGo files or its .env file.
- OGN or FlightLGo systemd services.
- Configuration backups.
- Other station utilities.

## Custom installation prefix

A custom prefix can be used:

    sudo PREFIX=/opt/ogn ./scripts/install.sh

The executable will be installed under:

    /opt/ogn/bin/

The uninstaller will be under:

    /opt/ogn/lib/ogn-location-manager/

Use the same PREFIX when running the uninstaller.
