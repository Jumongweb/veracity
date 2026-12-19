import socket

import pytest


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """CI uses fixtures only; any network access in a test is a failure (brief 26, replay invariant)."""
    def blocked(*a, **k):
        raise AssertionError("network access attempted in a test")
    monkeypatch.setattr(socket.socket, "connect", blocked)
