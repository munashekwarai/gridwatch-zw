# GridWatch ZW Security

Telemetry can reveal outages, occupancy patterns, critical equipment, and energy capacity. Restrict API and database access, use TLS and authenticated roles, encrypt backups, and define retention. The reference binds Compose to loopback, runs as a non-root user with a read-only filesystem, and uses parameterized SQLite writes.

Inputs have bounded numeric ranges, timezone-aware timestamps, a bounded source field, unique timestamps, and strict ordering. These controls protect analytics integrity but do not authenticate a physical device. A hardware adapter must add per-device identity, replay resistance, clock policy, transport encryption, and quarantine for implausible readings.

The simulator endpoint is operationally separate from real ingestion in a production design. Disable or authorize it so generated readings cannot contaminate real decisions.
