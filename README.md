# GridWatch ZW

**IoT · Energy · Data Engineering**

## Problem
Homes and small organizations lack historical evidence about grid, solar, battery, and load behavior.

## Who This Helps
Energy users evaluating resilience and sizing decisions.

## Why It Matters
Decisions based on memory can misjudge outage duration, battery depth, and energy availability.

## Constraints
The system must be inexpensive, inspectable, testable without paid services, conservative about claims, and safe with untrusted input. SQLite/local execution is the default; production deployments need deliberate persistence, identity, networking, and backup choices.

## Solution
A telemetry engine validates timestamped readings, detects outages/restorations, persists history, and calculates daily availability and energy estimates.

## Architecture
```mermaid
flowchart LR
  Simulator[Telemetry simulator] --> Validate[Reading validation]
  Device[Optional site adapter] --> Validate
  Validate --> Series[(Timestamped readings)]
  Series --> State[Grid-state detector]
  State --> Events[Outage / restoration events]
  Series --> Energy[Solar and battery analytics]
  Events & Energy --> Daily[Daily availability summary]
  Daily --> API[REST analytics API]
  API --> Dashboard[Web dashboard]
  Label[SIMULATED TELEMETRY label] --> Simulator
  Label --> Dashboard
```
See [architecture](docs/architecture.md).

## Features
The repository implements its domain engine, validation, durable/local state where applicable, executable interfaces, meaningful tests, structured errors, and automation.

## Technology Stack
Python 3.11 provides a portable typed core; FastAPI provides OpenAPI-backed HTTP endpoints; Typer provides operator-friendly commands; SQLite provides a zero-service evidence store. CloudForge instead uses Terraform, Docker, NGINX, and shell-based verification.

## Setup
```bash
python -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
```
Copy `.env.example` to `.env` only for local overrides; `.env` is ignored.

## Usage
```bash
python -m app.cli --help
uvicorn app.api:app --host 127.0.0.1 --port 8000
```
CloudForge users should follow `docs/deployment.md`.

## Testing
```bash
pytest -q
```
Tests exercise domain behavior and failure paths without paid infrastructure.

## Security
Inputs are bounded and validated, secrets are accepted through the environment rather than source, errors avoid sensitive internals, and CI runs tests. See [security](docs/security.md) and [threat model](docs/threat-model.md).

## Limitations
SIMULATED TELEMETRY is not national Zimbabwe electricity data and hardware integrations require site-specific adapters.

## Contributing
Read [CONTRIBUTING.md](CONTRIBUTING.md), add tests for behavior changes, and avoid real personal or secret data in fixtures.
