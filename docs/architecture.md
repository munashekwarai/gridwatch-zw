# GridWatch ZW Architecture

## System context

GridWatch accepts telemetry only after range validation and stores it as an ordered time series. The state detector translates voltage transitions into outage and restoration events. A separate analytics path integrates solar power over time, tracks battery depth, and computes observed grid availability. The REST layer serves both ingestion and analytics, while the dashboard consumes the same API. Simulation labels remain attached at generation, API, and presentation boundaries.

## Component diagram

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

## Data and control flow

The solid arrows show runtime data or control flow. Dotted arrows, where present, describe policy rather than runtime connectivity. Domain decisions remain independent of CLI and HTTP delivery so they can be tested without binding sockets or paid services. Inputs are validated before persistence or outbound I/O, and evidence is retained at the point where the system makes an operational decision.

## Trust boundaries

1. **External input boundary:** network targets, telemetry, identity requests, documents, logs, or field records are untrusted.
2. **Domain boundary:** validated values enter deterministic policy and state-transition logic.
3. **Persistence boundary:** parameterized or structured writes protect stored operational evidence.
4. **Operator boundary:** alerts, conflict choices, infrastructure deployment, and other consequential actions remain explicit operator responsibilities.

## Failure behavior

Adapters return explicit errors or states rather than manufacturing successful results. Timeouts and unavailable dependencies affect only the relevant operation. The limitations documented in the README define what cannot be inferred from the available evidence.
