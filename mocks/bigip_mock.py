"""Fausse API BIG-IP (F5) inspirée de l'iControl REST : /mgmt/tm/ltm/...
Sert uniquement à tester sans matériel. Données fictives."""
import base64

from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

USER, PASSWORD = "svc-mcp-ro", "change-me"

VIRTUALS = [
    {"name": "vs_web_443", "partition": "Common", "destination": "/Common/10.10.0.10:443", "pool": "/Common/pool_web", "enabled": True},
    {"name": "vs_api_8443", "partition": "Common", "destination": "/Common/10.10.0.11:8443", "pool": "/Common/pool_api", "enabled": True},
    {"name": "vs_legacy_80", "partition": "Common", "destination": "/Common/10.10.0.12:80", "pool": "/Common/pool_legacy", "enabled": True},
]
POOLS = {
    "pool_web": [("web01", "10.20.0.1:443", "up"), ("web02", "10.20.0.2:443", "up")],
    "pool_api": [("api01", "10.20.1.1:8443", "up"), ("api02", "10.20.1.2:8443", "down")],
    "pool_legacy": [("old01", "10.20.2.1:80", "down"), ("old02", "10.20.2.2:80", "down")],
}


def _authorized(request) -> bool:
    header = request.headers.get("authorization", "")
    if not header.startswith("Basic "):
        return False
    try:
        user, _, pwd = base64.b64decode(header[6:]).decode().partition(":")
    except ValueError:
        return False
    return user == USER and pwd == PASSWORD


def _deny():
    return JSONResponse({"code": 401, "message": "Authentication failed."}, status_code=401)


async def virtuals(request):
    if not _authorized(request):
        return _deny()
    items = [dict(v, fullPath=f"/{v['partition']}/{v['name']}") for v in VIRTUALS]
    return JSONResponse({"kind": "tm:ltm:virtual:virtualcollectionstate", "items": items})


async def pools(request):
    if not _authorized(request):
        return _deny()
    items = [{"name": n, "partition": "Common", "fullPath": f"/Common/{n}", "monitor": "/Common/http"} for n in POOLS]
    return JSONResponse({"kind": "tm:ltm:pool:poolcollectionstate", "items": items})


async def pool_members(request):
    if not _authorized(request):
        return _deny()
    name = request.path_params["name"]
    if name not in POOLS:
        return JSONResponse({"code": 404, "message": f"Object not found - {name}"}, status_code=404)
    items = [{"name": addr, "address": addr.split(":")[0], "node": node, "state": state,
              "session": "monitor-enabled"} for node, addr, state in POOLS[name]]
    return JSONResponse({"kind": "tm:ltm:pool:members:memberscollectionstate", "items": items})


app = Starlette(routes=[
    Route("/mgmt/tm/ltm/virtual", virtuals),
    Route("/mgmt/tm/ltm/pool", pools),
    Route("/mgmt/tm/ltm/pool/{name}/members", pool_members),
])
