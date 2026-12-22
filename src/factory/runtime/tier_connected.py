"""Trusted Connected product: local framed session synchronization."""

_SOURCE = r"""import argparse
import json
import socket
from concurrent.futures import ThreadPoolExecutor

LIMIT = 512

class LocalIdentity:
    # Synthetic boundary for the packaged protocol demo. No external provider.
    def allows(self, session, subject):
        return session in {"red", "blue"} and session == subject

class Session:
    def __init__(self, name, subject, provider):
        if not provider.allows(name, subject):
            raise PermissionError("session identity denied")
        self.name = name
        self.sequence = 0
        self.value = 0

    def apply(self, request):
        if (not isinstance(request, dict) or set(request) != {"version", "session", "seq", "delta"}
                or type(request["version"]) is not int or request["version"] != 1
                or request["session"] != self.name or type(request["seq"]) is not int
                or type(request["delta"]) is not int or not -10 <= request["delta"] <= 10):
            raise ValueError("invalid message")
        if request["seq"] != self.sequence + 1:
            raise ValueError("invalid sequence")
        self.sequence = request["seq"]
        self.value += request["delta"]
        return self.snapshot()

    def snapshot(self):
        return {"session": self.name, "seq": self.sequence, "value": self.value}

def decode_frame(channel):
    chunks = bytearray()
    while len(chunks) <= LIMIT:
        chunk = channel.recv(min(128, LIMIT + 1 - len(chunks)))
        if not chunk:
            break
        chunks.extend(chunk)
    if not chunks or len(chunks) > LIMIT:
        raise ValueError("invalid frame size")
    return json.loads(chunks)

def exchange(state, request, *, timeout=0.25):
    client, server = socket.socketpair()
    with client, server:
        client.settimeout(timeout)
        server.settimeout(timeout)
        payload = request if isinstance(request, bytes) else json.dumps(request).encode()
        if len(payload) > LIMIT:
            raise ValueError("invalid frame size")
        client.sendall(payload)
        client.shutdown(socket.SHUT_WR)
        response = state.apply(decode_frame(server))
        server.sendall(json.dumps(response).encode())
        server.shutdown(socket.SHUT_WR)
        return decode_frame(client)

def client_request(state, delta):
    return {"version": 1, "session": state.name, "seq": state.sequence + 1, "delta": delta}

def scenario(name, delta):
    state = Session(name, name, LocalIdentity())
    exchange(state, client_request(state, delta))
    try:
        exchange(state, b"")
    except ValueError:
        pass
    # Reconnect with a fresh transport, resume from authoritative sequence.
    return exchange(state, client_request(state, 1))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Socket-pair synchronization fixture")
    parser.add_argument("scenario", choices=("synchronize", "deny"))
    options = parser.parse_args()
    if options.scenario == "deny":
        try:
            Session("red", "blue", LocalIdentity())
        except PermissionError:
            parser.exit(2, "session identity denied\n")
    with ThreadPoolExecutor(max_workers=2) as executor:
        red = executor.submit(scenario, "red", 2)
        blue = executor.submit(scenario, "blue", 5)
        print(json.dumps([red.result(), blue.result()], sort_keys=True))
"""

_ASSET = "Synthetic protocol v1: one bounded JSON frame per local socket pair.\n"


def build_program(scaffold, case):
    return scaffold("session-sync.pyz", _SOURCE, _ASSET, (
        case(("synchronize",), '[{"seq": 2, "session": "red", "value": 3}, '
             '{"seq": 2, "session": "blue", "value": 6}]'),
        case(("deny",), "", 2),
    ))
