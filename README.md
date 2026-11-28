# n8n Resilience Templates

Production fault-tolerance templates for self-hosted n8n:
1. `01_async_webhook_on_received.json`: Immediate HTTP 200 decoupling (`responseMode: onReceived`) + payload guard.
2. `02_exponential_backoff_jitter.json`: Stochastic retry backoff (`0.75x-1.25x` jitter) against HTTP 429/502/504.
3. `03_dead_letter_queue_alert.json`: Atomic PostgreSQL DLQ persistence + critical alert sink.
