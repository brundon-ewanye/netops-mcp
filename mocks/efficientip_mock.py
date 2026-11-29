"""Fausse API EfficientIP SOLIDserver (DDI), inspirée de /rest/dns_rr_list et /rest/ip_free_address_list.
Données fictives, uniquement pour tester."""
import base64
import ipaddress

from starlette.applications import Starlette
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

USER, PASSWORD = "svc-mcp-ro", "change-me"

RECORDS = [
    {"rr_full_name": "www.demo.local", "rr_type": "A", "rr_value1": "10.10.0.10"},
    {"rr_full_name": "api.demo.local", "rr_type": "A", "rr_value1": "10.10.0.11"},
    {"rr_full_name": "legacy.demo.local", "rr_type": "A", "rr_value1": "10.10.0.12"},
    {"rr_full_name": "shop.demo.local", "rr_type": "CNAME", "rr_value1": "www.demo.local"},
]
USED_IPS = {"10.10.0.1", "10.10.0.10", "10.10.0.11", "10.10.0.12"}


def _ok(request) -> bool:
    h = request.headers.get("authorization", "")
    if not h.startswith("Basic "):
        return False
    try:
        u, _, p = base64.b64decode(h[6:]).decode().partition(":")
    except ValueError:
        return False
    return (u, p) == (USER, PASSWORD)


async def dns_rr_list(request):
    if not _ok(request):
        return JSONResponse({"errmsg": "Unauthorized"}, status_code=401)
    name = request.query_params.get("name", "")
    rtype = request.query_params.get("type", "")
    res = [r for r in RECORDS if name in r["rr_full_name"] and (not rtype or r["rr_type"] == rtype)]
    # SOLIDserver renvoie 204 quand il n'y a aucun résultat
    return JSONResponse(res) if res else Response(status_code=204)


async def ip_free_address_list(request):
    if not _ok(request):
        return JSONResponse({"errmsg": "Unauthorized"}, status_code=401)
    try:
        net = ipaddress.ip_network(request.query_params.get("subnet", ""), strict=False)
    except ValueError:
        return JSONResponse({"errmsg": "Invalid subnet"}, status_code=400)
    max_results = min(int(request.query_params.get("max", "5")), 50)
    free = [{"hostaddr": str(ip)} for ip in net.hosts() if str(ip) not in USED_IPS][:max_results]
    return JSONResponse(free)


app = Starlette(routes=[
    Route("/rest/dns_rr_list", dns_rr_list),
    Route("/rest/ip_free_address_list", ip_free_address_list),
])
