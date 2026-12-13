# Usage Guide

## Purpose

OGN Location Manager helps an administrator update the local identity and
geographic position of an OGN receiver station.

Typical situations include:

- Moving a receiver to another airport or airfield.
- Moving a receiver to another position within the same airfield.
- Relocating or replacing an antenna installation.
- Correcting receiver coordinates or altitude.
- Changing the station callsign.

## Run

Start the application with:

    sudo ogn-location-manager

The application attempts to discover the active OGN service and its
configuration automatically.

## Review the detected configuration

Before entering new values, check the displayed:

- Configuration file path.
- Current station callsign.
- Latitude.
- Longitude.
- Altitude.

If the detected configuration does not belong to the intended receiver,
cancel the operation.

## Enter new values

Enter the new callsign, latitude, longitude and altitude.

Press ENTER to keep an existing value.

The application validates the values before preparing any changes.

## FlightLGo synchronization

FlightLGo is optional.

If a compatible FlightLGo installation is detected and its service is
already running, the application prepares to synchronize:

- ICAO with the OGN station callsign.
- LAT with the OGN receiver latitude.
- LNG with the OGN receiver longitude.

The existing RADIUS value is preserved.

If FlightLGo is detected but is not running, its configuration is left
unchanged and the service is not started.

If FlightLGo is not detected, the OGN operation can continue independently.

FlightLGo connects to the OGN APRS stream, monitors aircraft activity within
a radius around an airfield and helps detect takeoffs and landings and report
events to OGN FlightLog.

FlightLGo is not an OGN FlightBook component.

## Confirm changes

Review the proposed changes carefully.

The application requires the exact confirmation:

    YES

Any other response cancels the operation.

## Backups and recovery

Before modifying a configuration file, the application creates a timestamped
backup beside the original file.

The backup is checked against the original file.

If an operation fails, the application attempts to restore the original
configuration and verify the restored contents.

Do not delete backups until the new configuration has been checked and the
receiver and any applicable monitoring service are operating correctly.

## After a successful update

Check the application result.

When OGN was running and its configuration changed, the application restarts
the OGN service and verifies the receiver processes.

When FlightLGo was running and its configuration changed, the application
restarts FlightLGo and checks that it is active.

A service that was already stopped is not automatically started.

## Important limitations

OGN Location Manager updates local station configuration only.

It does not register a new airport or airfield in external OGN databases,
OGN FlightBook or other third-party services.

It does not change the station's radio hardware, antenna, receiver frequency
or other unrelated OGN settings.
