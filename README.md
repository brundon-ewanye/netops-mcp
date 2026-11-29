# netops-mcp
![CI](https://github.com/brundon-ewanye/netops-mcp/actions/workflows/ci.yml/badge.svg)

Serveur MCP **en lecture seule** pour interroger une infrastructure réseau (load balancer BIG-IP, DDI EfficientIP) depuis une IA.
Les équipements sont simulés par deux fausses API inspirées de l'iControl REST (F5) et de l'API SOLIDserver (EfficientIP).

## Architecture

    Client MCP (Inspector / script / IA)  --stdio-->  netops-mcp  --HTTP-->  fausse API BIG-IP   (:8001)
                                                                   --HTTP-->  fausse API EfficientIP (:8002)

## Outils exposés
| Outil | Rôle |
|---|---|
| list_virtual_servers | VIP du BIG-IP et pool associé |
| get_pool_status | état des membres d'un pool, santé ok/degraded/down |
| list_degraded_pools | pools avec au moins un membre down |
| search_dns_record | recherche DNS dans EfficientIP |
| find_free_ip | IP libres d'un sous-réseau (IPAM) |

## Lancer
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    docker compose up -d --build          # ou lancer les deux mocks avec uvicorn
    python client_demo.py                 # démo en ligne de commande
    npx @modelcontextprotocol/inspector python -m server.mcp_server   # interface web
    python -m pytest -q                   # tests

## Choix de sécurité
- Lecture seule : aucun outil n'écrit sur les équipements, compte de service à droits minimaux en production.
- Entrées validées (regex) avant toute requête : le modèle peut produire des paramètres inattendus.
- Secrets en variables d'environnement (BIGIP_URL/USER/PASSWORD, EIP_URL/USER/PASSWORD), jamais dans le code.
- Journal d'audit de chaque appel d'outil (sur stderr).
- Conteneur non-root.

## Pistes d'évolution
Vraie authentification par jeton, TLS vérifié, NetBox comme source de vérité, transport HTTP avec authentification, limitation de débit, tests de contrat contre les vraies API.
