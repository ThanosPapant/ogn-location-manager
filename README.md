# OGN Location Manager

OGN Location Manager is an independent Linux utility for discovering and
managing the location settings of Open Glider Network (OGN) receiver stations.

## Why use OGN Location Manager?

It helps administrators update an OGN receiver station when its physical
location or station identity changes.

Typical use cases include:

- Relocating a receiver to another airport or airfield.
- Moving a receiver to a different position within the same airfield.
- Changing the receiver or antenna installation location.
- Correcting geographic coordinates or receiver altitude.
- Changing the station callsign.

The application discovers the active OGN configuration and provides a
guided process for updating the station identity and location.

## Features

- Automatic discovery of a compatible OGN service and configuration.
- Station callsign update.
- Receiver latitude and longitude update.
- Receiver altitude update.
- Input validation.
- Timestamped configuration backups.
- Verified and atomic configuration writes.
- Explicit confirmation before applying changes.
- Service and process verification after restart.
- Automatic rollback attempts if an operation fails.
- Optional FlightLGo synchronization.
## How is the receiver's location determined?

OGN Location Manager does not guess the receiver's physical location or rely on IP-based geolocation services.

First, it automatically identifies the active OGN receiver installation and traces its startup configuration to locate the actual configuration file used by that receiver. If it cannot identify exactly one active OGN configuration, it stops without making changes.

It then displays the detected station callsign and the current latitude, longitude and altitude.

The administrator enters the new coordinates, preferably obtained from a GPS device or another reliable source at the receiver's actual installation site. The tool does not independently verify the receiver's physical position.

Before applying any changes, the tool displays the proposed updates for review and requires explicit confirmation by typing `YES`.

It also creates and verifies backups before making changes, and checks the relevant services and processes after the update.

**In short:** the tool identifies the correct active OGN configuration; the administrator verifies the receiver's actual physical location and approves the new coordinates.
## FlightLGo integration

FlightLGo integration is automatic when a compatible installation is
detected and its service is already running.

The manager synchronizes:

- FlightLGo ICAO with the OGN station callsign.
- FlightLGo LAT and LNG with the OGN receiver coordinates.

The existing FlightLGo RADIUS value is preserved.

If FlightLGo is installed but stopped, it is left unchanged and is not
started automatically.

If a FlightLGo service is detected but its environment file cannot be identified, read or validated, the manager stops before changing either configuration. It never silently skips an incomplete FlightLGo integration.

FlightLGo is optional and is not required for OGN Location Manager to work.

FlightLGo connects to the OGN APRS stream, monitors aircraft activity within
a radius around an airfield and helps detect takeoffs and landings and report
events to OGN FlightLog. It is not an OGN FlightBook component.

## Installation

Requirements:

- Linux
- Python 3
- Bash
- Root privileges for installation and configuration changes

No third-party Python packages are required.

From the project directory:

    sudo ./scripts/install.sh

The executable is installed as:

    /usr/local/bin/ogn-location-manager

## Usage

Run:

    sudo ogn-location-manager

The application discovers the active OGN configuration, displays the
current station settings and asks for the new values.

Review the proposed changes carefully. Type `YES` only when you want to
apply them.

Press ENTER at an individual input prompt to keep its current value.

See:

- [Installation and Removal](docs/installation.md)
- [Usage Guide](docs/usage.md)
- [Safety and Configuration Protection](docs/safety.md)

## Uninstallation

Run:

    sudo /usr/local/lib/ogn-location-manager/uninstall.sh

Uninstallation removes only the OGN Location Manager application files.
It does not remove or modify OGN or FlightLGo configurations, backups,
systemd services or other station utilities.

## Safety

The project follows these safety principles:

- Configuration backups before modifications.
- Validation of requested values.
- Explicit confirmation before applying changes.
- Atomic writes and content verification.
- Restart only services that were already running.
- Verification after service restart.
- Automatic rollback attempts when an operation fails.
- No automatic starting of previously stopped services.

The installer and uninstaller do not modify OGN or FlightLGo configuration
and do not start, stop or restart services.

## Important limitation

OGN Location Manager updates the receiver's local configuration.

It does not automatically register a new airport or airfield in external
OGN databases, OGN FlightBook or other third-party services.

## Project status

**Development version — not yet a production release.**

The current implementation is being tested on a Raspberry Pi.
Compatibility with different OGN installations must be validated before
the first stable release.

Do not use this development version to modify production receiver
configurations without understanding the risks and maintaining independent
backups.

## License

This project is distributed under the MIT License.
See [LICENSE](LICENSE).
