"""Serveur MCP réseau, lecture seule : BIG-IP (load balancer) et EfficientIP (DDI)."""
import logging
import re
import sys

from mcp.server.mcpserver import MCPServer

from server import clients

# Les logs vont sur stderr : stdout est réservé au protocole MCP (transport stdio).
logging.basicConfig(stream=sys.stderr, level=logging.INFO,
                    format="%(asctime)s AUDIT %(message)s")
log = logging.getLogger("netops-mcp")

mcp = MCPServer("netops-mcp")

NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")          # noms de pool / hôtes
SUBNET_RE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}/\d{1,2}$")
TYPE_RE = re.compile(r"^[A-Z]{1,10}$")


def _check(value: str, regex: re.Pattern, label: str) -> str:
    # Valide les entrées venant du LLM avant de construire une URL ou une requête.
    if not regex.match(value):
        raise ValueError(f"{label} invalide : {value!r}")
    return value


@mcp.tool()
def list_virtual_servers() -> list[dict]:
    """Liste les serveurs virtuels (VIP) du BIG-IP avec leur adresse et leur pool."""
    log.info("list_virtual_servers")
    data = clients.bigip_get("/mgmt/tm/ltm/virtual")
    return [{"name": v["name"], "destination": v["destination"].split("/")[-1],
             "pool": v.get("pool", "").split("/")[-1], "enabled": v.get("enabled", False)}
            for v in data.get("items", [])]


@mcp.tool()
def get_pool_status(pool_name: str) -> dict:
    """Donne l'état des membres d'un pool BIG-IP (up/down) et un résumé de santé."""
    _check(pool_name, NAME_RE, "pool_name")
    log.info("get_pool_status pool=%s", pool_name)
    data = clients.bigip_get(f"/mgmt/tm/ltm/pool/{pool_name}/members")
    members = [{"member": m["name"], "state": m["state"]} for m in data.get("items", [])]
    up = sum(1 for m in members if m["state"] == "up")
    health = "ok" if up == len(members) else ("degraded" if up else "down")
    return {"pool": pool_name, "health": health, "up": up, "total": len(members), "members": members}


@mcp.tool()
def list_degraded_pools() -> list[dict]:
    """Liste les pools BIG-IP dont au moins un membre est down."""
    log.info("list_degraded_pools")
    pools = clients.bigip_get("/mgmt/tm/ltm/pool").get("items", [])
    out = []
    for p in pools:
        status = get_pool_status(p["name"])
        if status["health"] != "ok":
            out.append({k: status[k] for k in ("pool", "health", "up", "total")})
    return out


@mcp.tool()
def search_dns_record(name: str, record_type: str = "") -> list[dict]:
    """Cherche des enregistrements DNS dans EfficientIP (nom partiel accepté, type optionnel : A, CNAME...)."""
    _check(name, NAME_RE, "name")
    if record_type:
        _check(record_type, TYPE_RE, "record_type")
    log.info("search_dns_record name=%s type=%s", name, record_type)
    rows = clients.eip_get("/rest/dns_rr_list", {"name": name, "type": record_type})
    return [{"name": r["rr_full_name"], "type": r["rr_type"], "value": r["rr_value1"]} for r in rows]


@mcp.tool()
def find_free_ip(subnet: str, count: int = 3) -> list[str]:
    """Propose des adresses IP libres dans un sous-réseau (ex. 10.10.0.0/24) via l'IPAM EfficientIP."""
    _check(subnet, SUBNET_RE, "subnet")
    count = max(1, min(count, 10))
    log.info("find_free_ip subnet=%s count=%d", subnet, count)
    rows = clients.eip_get("/rest/ip_free_address_list", {"subnet": subnet, "max": count})
    return [r["hostaddr"] for r in rows]


if __name__ == "__main__":
    mcp.run()  # transport stdio par défaut
