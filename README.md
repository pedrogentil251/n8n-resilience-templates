# n8n Resilience Templates

Early-stage, open-source templates for making self-hosted n8n workflows survive unreliable upstream APIs (HTTP 429, timeouts, 502/504). Built and tested on a single-node setup (n8n + PostgreSQL).

## The problem

A synchronous n8n webhook that calls a flaky API loses the incoming request when the API times out or rate-limits. There is no retry and no record of what was lost.

## What is in this repo

| File | Purpose |
|---|---|
| `workflows/00_baseline_vulneravel.json` | Baseline: synchronous webhook, no retry (the vulnerable control) |
| `workflows/01_async_webhook_on_received.json` | Immediate HTTP 200 (`responseMode: onReceived`) plus payload guard |
| `workflows/02_exponential_backoff_jitter.json` | Retry with exponential backoff and jitter (0.75x to 1.25x) on 429/502/504 |
| `workflows/03_dead_letter_queue_alert.json` | Failed events saved to a PostgreSQL dead letter queue (`dlq_events`) with the original payload, plus an alert |
| `infra/chaos_api.py` | Simulated unstable API that returns timeouts and 429s on purpose |
| `infra/init_dlq.sql` | Creates the `dlq_events` table |
| `scripts/stress_test.py` | Sends requests to the baseline and to the hardened pipeline and prints a scoreboard |

## Test result (controlled simulation)

The upstream is **not a real service**: it is `chaos_api.py`, programmed to fail. In one clean run:

- Baseline workflow: **0 of 12** requests accepted.
- Hardened pipeline: **25 of 25** requests accepted, with retries on 429.
- Events that exhausted their retries stayed in `dlq_events` with the original payload.

These numbers show the pattern works against a simulated failure profile. They are not production metrics.

## Setup

    cp .env.example .env        # then edit the values
    export DB_PASSWORD='your_local_password'
    ./setup.sh

`setup.sh` refuses to start if `DB_PASSWORD` is not set. Never commit real credentials.

Import the JSON files from `workflows/` into n8n, create the table with `infra/init_dlq.sql`, start `infra/chaos_api.py`, then run:

    python3 scripts/stress_test.py

## Status and roadmap

Early stage, one maintainer. Planned: single-command Docker Compose setup, CI checks for the workflow JSON, typed payload contracts, and more failure scenarios in the chaos API.

## License

MIT. See `LICENSE`.
