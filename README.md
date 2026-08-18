# GridWatch ZW

**IoT · Energy · Data Engineering · Analytics**

GridWatch ZW converts local energy telemetry into outage, restoration, availability, battery, solar, and load evidence. Hardware is optional.

> **SIMULATED TELEMETRY — generated readings are not Zimbabwe national electricity data.**

## Problem

Homes, offices, clinics, and small businesses may depend on grid, solar, batteries, and generators but retain no reliable history. They remember that power failed “several times” without knowing when, for how long, how deeply the battery discharged, or whether solar covered the load.

## Who This Helps

Site owners, facilities teams, solar installers, small IT departments, and researchers evaluating a specific site's energy resilience without requiring national utility data.

## Why It Matters

Battery sizing, critical-load planning, maintenance, and solar investment decisions based only on memory can be expensive or unsafe. Timestamped evidence distinguishes recurring outages from isolated incidents and separates grid availability from the performance of local backup systems.

## Constraints

Hardware cannot be required. Readings may arrive from a simulator or a future site adapter, must carry timezone-aware timestamps, and are processed in order so outage duration is defensible. SQLite and one process target a single-site deployment. Generated values must remain explicitly identified as simulated.

## Solution

Validated readings are stored as an ordered time series. Grid voltage below 180 V is treated as unavailable. State transitions create immutable outage and restoration events; restoration records exact observed duration. Daily analytics weight availability by elapsed time, integrate solar and load power using trapezoidal energy estimates, track battery minimums, and expose observation coverage so missing data is never reported as perfect availability.

## Architecture

```mermaid
flowchart LR
 Simulator[Seeded simulator] --> Validate[Telemetry validation]
 Adapter[Optional site adapter] --> Validate
 Validate --> Series[(SQLite time series)]
 Series --> State[Grid transition detector]
 State --> Events[(Outage / restoration events)]
 Series --> Energy[Time-weighted energy analytics]
 Events & Energy --> Daily[Daily evidence summary]
 Daily --> API[FastAPI]
 API --> Dashboard[Responsive operations dashboard]
 Label[SIMULATED TELEMETRY] --> Simulator
 Label --> Dashboard
```

See [architecture](docs/architecture.md), [security](docs/security.md), and [threat model](docs/threat-model.md).

## Implemented Features

- Grid voltage/state, battery percentage/voltage, solar watts, load watts, source, and timezone-aware timestamps.
- Validation with realistic operational bounds and strictly increasing ingestion order.
- SQLite time-series storage with unique timestamps and indexed history.
- Outage and restoration events with observed duration.
- Time-weighted daily availability and explicit coverage seconds.
- Trapezoidal solar and load Wh estimates, minimum battery, and outage counts.
- Latest telemetry, event history, daily analytics, health, ingestion, and simulation REST endpoints.
- Deterministic seeded simulator with configurable count and repeatable outage windows.
- Responsive dashboard that refreshes latest state, daily evidence, and recent transitions.
- CLI simulation and reporting workflows.
- Non-root, read-only container deployment with durable storage.

## Technology Stack

Python dataclasses hold validated domain values. SQLite provides local durable telemetry and event storage. FastAPI supplies validated REST ingestion and OpenAPI. Typer supports field/operator commands. A dependency-free HTML/CSS/JavaScript dashboard consumes the same API. Pytest verifies analytics, transitions, ordering, simulation honesty, and HTTP workflows.

## Setup

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
```

## Usage

Generate one day of clearly labelled data and print its report:

```bash
gridwatch simulate --database ./data/gridwatch.db --count 96 --seed 263
gridwatch report --database ./data/gridwatch.db --day 2026-01-01
```

Start the API and dashboard:

```bash
GRIDWATCH_DB=./data/gridwatch.db uvicorn app.api:app --host 127.0.0.1 --port 8002
curl -X POST 'http://127.0.0.1:8002/simulator/run?count=96&seed=263'
xdg-open http://127.0.0.1:8002/
```

Container:

```bash
docker compose up --build -d
curl http://127.0.0.1:8002/health
```

## Testing

```bash
pytest -q
python -m compileall -q app tests
```

Tests prove bounds, state transitions, restoration duration, timestamp conflict handling, time-weighted availability, energy integration, no-data behavior, deterministic simulation, REST behavior, and the simulation disclaimer.

## Security

Treat telemetry as operationally sensitive: it can reveal occupancy, equipment use, and site outages. Bind locally or add authenticated authorization, TLS, rate limiting, retention, and encrypted backups. A hardware adapter must authenticate devices and prevent replay. The reference simulator endpoint should be disabled or separately authorized in a real deployment.

## Limitations

- No claim about Zimbabwe's national grid, utility schedules, or any site not connected to this instance.
- Voltage threshold is configurable only in code in this reference and may require site-specific electrical engineering review.
- Energy values estimate Wh from sampled instantaneous power; they are not revenue-grade metering.
- Gaps reduce coverage; availability covers observed intervals only.
- No MQTT adapter, device provisioning, generator telemetry, forecasting, or notification delivery.
- SQLite and a single ingestion process are not a multi-site high-availability pipeline.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). Fixtures and generated data must state **SIMULATED TELEMETRY** and must never be represented as national statistics.
