# GridWatch ZW Architecture

GridWatch separates telemetry production, ordered ingestion, transition detection, immutable evidence, analytics, and presentation. The simulator is a replaceable adapter and its source label is stored on every generated reading.

```mermaid
sequenceDiagram
 participant S as Simulator / site adapter
 participant I as Ingestion service
 participant R as SQLite
 participant A as Analytics
 participant D as Dashboard
 S->>I: timezone-aware reading
 I->>I: validate bounds and ordering
 I->>R: append reading
 I->>R: compare previous grid state
 alt state changed to DOWN
  I->>R: append OUTAGE event
 else state changed to UP
  I->>R: append RESTORATION + duration
 end
 D->>A: daily evidence request
 A->>R: ordered interval readings + events
 A-->>D: coverage, availability, Wh, battery, outages
```

## Data model

`readings` has a unique UTC timestamp, voltage, battery, solar, load, and source. `events` references the transition reading and retains outage start and duration. Indexes support interval analytics and recent events. Strict timestamp order prevents a late reading from silently rewriting an already-derived outage.

## Analytics

Availability is elapsed grid-up seconds divided by covered seconds, not reading count. Solar and load energy use trapezoidal integration between consecutive power samples. Analytics report coverage separately and return `null` availability when no interval exists. This prevents missing telemetry from appearing as 100% reliability.

## Simulation boundary

The deterministic generator uses seeded noise, a daylight curve, load variation, battery response, and explicit synthetic outage windows. Every generated reading uses `SIMULATED TELEMETRY`. It is a software test and demonstration source, not evidence about Zimbabwe's national grid.
