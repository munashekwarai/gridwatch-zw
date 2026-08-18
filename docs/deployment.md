# GridWatch ZW Deployment

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
GRIDWATCH_DB=/var/lib/gridwatch/gridwatch.db uvicorn app.api:app --host 127.0.0.1 --port 8002
```

Or run `docker compose up --build -d`. The reference publishes only on loopback and stores SQLite in a named volume. Add an authenticated TLS reverse proxy before remote access.

Back up SQLite using its online backup API or stop writers before copying. Encrypt and test restores. After recovery, confirm `/telemetry/latest`, recent `/events`, and a known daily report before resuming decisions. Use one writer process per SQLite file; multi-site ingestion needs a server database or event broker.

A hardware deployment should buffer readings locally, synchronize monotonically, preserve original capture timestamps, monitor clock drift, and expose adapter health separately from grid state.
