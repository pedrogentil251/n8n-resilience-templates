#!/usr/bin/env python3
from concurrent.futures import ThreadPoolExecutor, as_completed
import json, logging, random, time
from typing import Dict, List, Tuple
import urllib.error, urllib.request

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s", datefmt="%H:%M:%S")
LOG = logging.getLogger("stress_test")
BASE = "http://127.0.0.1:5678/webhook/baseline-vulneravel"
RES = "http://127.0.0.1:5678/webhook/dlq-pipeline"
HLT = "http://127.0.0.1:8001/health"

def fire(url: str, idx: int, to: float) -> Tuple[int, float]:
    body = json.dumps({"lead_id": f"LEAD-{idx:03d}", "phone": f"551199999{idx:04d}"}).encode("utf-8")
    req = urllib.request.Request(url=url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=to) as r:
            return r.status, (time.perf_counter() - t0) * 1000.0
    except urllib.error.HTTPError as e:
        return e.code, (time.perf_counter() - t0) * 1000.0
    except Exception:
        return 504, (time.perf_counter() - t0) * 1000.0

def burst(label: str, url: str, total: int) -> None:
    LOG.info("=== %s (%d reqs) ===", label, total)
    with ThreadPoolExecutor(max_workers=total) as ex:
        res: List[Tuple[int, float]] = [f.result() for f in as_completed([ex.submit(fire, url, i, 15.0) for i in range(1, total + 1)])]
    ok = sum(1 for c, _ in res if 200 <= c < 300)
    lats = sorted(l for _, l in res)
    p95 = lats[int(len(lats) * 0.95) - 1]
    summary: Dict[str, object] = {"aceitos_200": ok, "perdidos_502_504": total - ok, "latencia_p95_ms": round(p95, 1)}
    LOG.info("PLACAR -> %s\n", json.dumps(summary, ensure_ascii=False))

if __name__ == "__main__":
    burst("CENARIO 1: WEBHOOK PADRAO SINCRONO", BASE, 12)
    time.sleep(2.0)
    burst("CENARIO 2: PIPELINE BLINDADO (onReceived + JITTER + DLQ)", RES, 25)
    time.sleep(4.0)
    for att in range(3):
        try:
            with urllib.request.urlopen(HLT, timeout=3.0) as resp:
                LOG.info("TELEMETRIA CHAOS API: %s", resp.read().decode("utf-8"))
                break
        except Exception:
            time.sleep((0.5 * (2 ** att)) * random.uniform(0.75, 1.25))
