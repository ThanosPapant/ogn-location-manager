# Safety and Configuration Protection

OGN Location Manager can modify receiver configuration files and restart
services. These operations must be handled carefully.

## Before applying changes

- Review all proposed values.
- Confirm that the detected configuration belongs to the intended receiver.
- Maintain independent backups of important configuration files.
- Do not interrupt power during a configuration update.

## Configuration protection

The manager is designed to:

1. Validate input values.
2. Request explicit confirmation.
3. Create backups before writing.
4. Verify written configuration files.
5. Restart only services that were already running.
6. Verify service operation after restart.
7. Restore original files if an operation fails.

## FlightLGo

FlightLGo synchronization is automatic when a compatible installation is
detected and its service is running.

The monitoring radius is preserved.

A stopped FlightLGo service must not be modified or started automatically.

## Development warning

This project is under development. Its discovery and recovery procedures
must be tested against different OGN installations before production use.
