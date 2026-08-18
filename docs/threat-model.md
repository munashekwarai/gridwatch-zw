# GridWatch ZW Threat Model

## Assets

Telemetry integrity, outage duration, energy analytics, site privacy, device identity, historical availability, and service availability.

| Threat | Current control | Deployment requirement |
|---|---|---|
| Fabricated national claims | Persistent `SIMULATED TELEMETRY` labels and documentation | Governance over exports and presentations |
| Forged device readings | Bounds and ordered timestamps only | Device authentication, signatures, replay defense |
| Reordered or duplicate data | Strictly increasing timestamps and unique database constraint | Quarantine/reconciliation pipeline for delayed devices |
| Analytics manipulation through gaps | Explicit coverage and null no-data availability | Gap alerting and device-health monitoring |
| SQL injection | Parameterized statements | Least-privilege filesystem/service account |
| Sensitive pattern disclosure | Local binding and separate data volume | Authentication, authorization, TLS, retention, encryption |
| Simulator contamination | Explicit source and label | Disable or authorize simulator in real deployments |
| Resource exhaustion | API numeric/count bounds | Rate limits, payload limits, monitoring, multi-site broker |

## Residual risk

Voltage alone does not prove utility cause, national conditions, physical infrastructure ownership, or meter accuracy. Sampled power integration is an estimate. A compromised application host or sensor can falsify readings. The platform does not claim revenue-grade measurement, forecasting, or certified electrical safety decisions.
