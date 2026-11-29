import pytest

from server import mcp_server as t


def test_list_virtual_servers():
    names = {v["name"] for v in t.list_virtual_servers()}
    assert {"vs_web_443", "vs_api_8443", "vs_legacy_80"} <= names


def test_pool_health():
    assert t.get_pool_status("pool_web")["health"] == "ok"
    assert t.get_pool_status("pool_api")["health"] == "degraded"
    assert t.get_pool_status("pool_legacy")["health"] == "down"


def test_degraded_pools():
    assert {p["pool"] for p in t.list_degraded_pools()} == {"pool_api", "pool_legacy"}


def test_dns_search():
    assert t.search_dns_record("www")[0]["value"] == "10.10.0.10"
    assert t.search_dns_record("demo", "CNAME")[0]["name"] == "shop.demo.local"
    assert t.search_dns_record("inexistant") == []


def test_free_ip_skips_used():
    assert t.find_free_ip("10.10.0.0/24", 3) == ["10.10.0.2", "10.10.0.3", "10.10.0.4"]


@pytest.mark.parametrize("bad", ["../etc/passwd", "pool;rm -rf", "a" * 100, ""])
def test_input_validation_rejects_injection(bad):
    with pytest.raises(ValueError):
        t.get_pool_status(bad)


def test_bad_subnet_rejected():
    with pytest.raises(ValueError):
        t.find_free_ip("10.0.0.0/24; DROP")
