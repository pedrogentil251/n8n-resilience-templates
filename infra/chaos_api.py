#!/usr/bin/env python3
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, logging, threading, time
from typing import Deque, Dict, Optional, Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOG = logging.getLogger("chaos_api")
LOCK = threading.Lock()
TS: Deque[float] = deque()
METRICS: Dict[str, int] = {"timeouts_504": 0, "ok_200": 0, "rate_429": 0, "dlq_alerts": 0}

def allow() -> Tuple[bool, float]:
    now = time.monotonic()
    with LOCK:
        while TS and (now - TS[0]) > 1.0:
            TS.popleft()
        if len(TS) >= 3:
            return False, max(0.1, round(1.0 - (now - TS[0]), 2))
        TS.append(now)
        return True, 0.0

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, fmt: str, *args: object) -> None:
        return
    def _json(self, code: int, data: Dict[str, object], hdrs: Optional[Dict[str, str]] = None) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        for k, v in (hdrs or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)
    def _body(self) -> Dict[str, object]:
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0:
            return {}
        try:
            obj = json.loads(self.rfile.read(n).decode("utf-8"))
            return obj if isinstance(obj, dict) else {"raw": obj}
        except Exception:
            return {}
    def do_GET(self) -> None:
        self._json(200, {"status": "healthy", "metrics": METRICS}) if self.path == "/health" else self._json(404, {"error": "not_found"})
    def do_POST(self) -> None:
        data = self._body()
        if self.path == "/slow-sync":
            time.sleep(11.0)
            METRICS["timeouts_504"] += 1
            LOG.warning("SLOW_SYNC 11s | lead_id=%s", data.get("lead_id"))
            self._json(504, {"error": "Gateway Timeout"})
        elif self.path == "/api/ai-process":
            ok, wait = allow()
            if not ok:
                METRICS["rate_429"] += 1
                LOG.warning("HTTP 429 | lead_id=%s | retry=%ss", data.get("lead_id"), wait)
                self._json(429, {"error": "Too Many Requests", "retry_after": wait}, {"Retry-After": str(wait)})
                return
            time.sleep(0.15)
            METRICS["ok_200"] += 1
            LOG.info("HTTP 200 OK | lead_id=%s", data.get("lead_id"))
            self._json(200, {"status": "processed", "lead_id": data.get("lead_id")})
        elif self.path == "/alert-sink":
            METRICS["dlq_alerts"] += 1
            LOG.error("ALERTA DLQ | %s", json.dumps(data, ensure_ascii=False))
            self._json(200, {"alert_acknowledged": True})
        else:
            self._json(404, {"error": "unknown"})

if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 8001), Handler)
    LOG.info("Chaos API ativa em 127.0.0.1:8001")
    srv.serve_forever()
