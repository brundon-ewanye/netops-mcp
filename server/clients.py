"""Clients HTTP en lecture seule vers BIG-IP et EfficientIP.
Configuration par variables d'environnement : aucun secret dans le code."""
import os

import requests

TIMEOUT = 5


def _cfg(prefix: str, default_url: str):
    return (
        os.environ.get(f"{prefix}_URL", default_url),
        (os.environ.get(f"{prefix}_USER", "svc-mcp-ro"), os.environ.get(f"{prefix}_PASSWORD", "change-me")),
    )


def bigip_get(path: str):
    url, auth = _cfg("BIGIP", "http://localhost:8001")
    r = requests.get(url + path, auth=auth, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def eip_get(path: str, params: dict | None = None):
    url, auth = _cfg("EIP", "http://localhost:8002")
    r = requests.get(url + path, auth=auth, params=params, timeout=TIMEOUT)
    r.raise_for_status()
    return [] if r.status_code == 204 else r.json()
