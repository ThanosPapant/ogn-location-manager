# OGN Location Manager

OGN Location Manager is an independent Linux utility for discovering and
managing the location settings of Open Glider Network (OGN) receiver stations.

## Why use OGN Location Manager?

OGN Location Manager makes it easy to update an OGN receiver station when its
physical location or station identity changes.

It is particularly useful when:

- An OGN receiver station is relocated to another airport or airfield.
- A receiver is moved to a different position within the same airfield.
- The receiver installation or antenna location changes.
- Geographic coordinates or receiver altitude need to be corrected.
- The station callsign needs to be changed.

Instead of manually searching for and editing configuration files,
administrators can use OGN Location Manager to update station settings
through a guided process, with automatic backups, validation and verification.

The manager can update:

- OGN station callsign
- Receiver latitude
- Receiver longitude
- Receiver altitude

## FlightLGo integration

FlightLGo integration is automatic when a compatible FlightLGo installation
is detected and its service is already running.

The manager synchronizes its station identifier and coordinates with the
OGN receiver. The existing monitoring radius is preserved.

If FlightLGo is installed but stopped, it is left unchanged and is not
started automatically.

FlightLGo is not required for OGN Location Manager to operate.

## Safety

The project is being developed with the following safety principles:

- Configuration backups before modifications
- Validation of requested values
- Explicit confirmation before applying changes
- Verification after writing configuration files
- Service and process verification after restart
- Automatic rollback when an operation fails
- No automatic starting of previously stopped services

## Important limitation

OGN Location Manager updates the receiver's local configuration.
It does not automatically register a new airport or airfield in external
OGN databases, OGN FlightBook or other third-party services.

## Requirements

- Linux
- Python 3
- An OGN receiver installation compatible with the supported configuration
  discovery mechanism
- Root privileges for configuration changes

Python standard library only. No third-party Python packages are currently
required.

## Project status

**Development version — not yet a production release.**

The current implementation is an early prototype being tested on a Raspberry Pi.
Compatibility with different OGN installations must be validated before the
first stable release.

Do not use this development version to modify production receiver
configurations without understanding the risks and maintaining independent
backups.

## License

This project is distributed under the MIT License.
See [LICENSE](LICENSE).
