"""Metrik tiap langkah dan notifikasi kegagalan (log + webhook opsional)."""
import json
import logging
import os
import time
from contextlib import contextmanager
from datetime import datetime, timezone

import requests

from src.config import get_paths

log = logging.getLogger("pipeline")


def _append(filename: str, record: dict) -> None:
    logs = get_paths().logs
    logs.mkdir(parents=True, exist_ok=True)
    record = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), **record}
    with open(logs / filename, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, default=str) + "\n")


def send_alert(step: str, message: str) -> None:
    _append("alerts.log", {"level": "ERROR", "step": step, "message": message})
    log.error("ALERT [%s] %s", step, message)
    url = os.getenv("ALERT_WEBHOOK_URL")
    if url:
        try:
            # "content" dipakai Discord, "text" dipakai Slack
            text = f"Pipeline gagal di {step}: {message}"
            requests.post(url, json={"content": text, "text": text}, timeout=10).raise_for_status()
        except requests.RequestException as exc:
            log.warning("Webhook gagal dikirim: %s", type(exc).__name__)


@contextmanager
def monitored(step: str):
    """Catat durasi dan status; kirim alert bila langkah gagal."""
    start = time.time()
    info: dict = {}
    try:
        yield info
    except Exception as exc:
        _append("metrics.jsonl", {"step": step, "status": "failed",
                                  "seconds": round(time.time() - start, 2)})
        send_alert(step, f"{type(exc).__name__}: {exc}")
        raise
    _append("metrics.jsonl", {"step": step, "status": "success",
                              "seconds": round(time.time() - start, 2), **info})