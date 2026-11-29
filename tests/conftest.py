import os
import threading
import time

import pytest
import uvicorn

from mocks.bigip_mock import app as bigip_app
from mocks.efficientip_mock import app as eip_app


def _serve(app, port):
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    return server


@pytest.fixture(scope="session", autouse=True)
def mocks():
    # Démarre les fausses API sur des ports de test, puis pointe le serveur MCP dessus.
    os.environ["BIGIP_URL"] = "http://127.0.0.1:18001"
    os.environ["EIP_URL"] = "http://127.0.0.1:18002"
    s1, s2 = _serve(bigip_app, 18001), _serve(eip_app, 18002)
    yield
    s1.should_exit = s2.should_exit = True
