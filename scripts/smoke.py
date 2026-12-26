#!/usr/bin/env python3
import argparse
import base64
import datetime
import hashlib
import http.client
import json
import os
from pathlib import Path
import secrets
import socket
import ssl
import sqlite3
import subprocess
import time


ROOT = Path(__file__).resolve().parents[1]


def docker_command():
    result = subprocess.run(["docker", "info"], capture_output=True, text=True)
    if result.returncode == 0:
        return ["docker"]
    if "permission denied" not in result.stderr.lower():
        raise RuntimeError(result.stderr.strip())
    subprocess.run(["sudo", "-n", "docker", "info"], check=True, capture_output=True)
    return ["sudo", "-n", "docker"]


def request(port, path, method="GET", body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        conn.close()


def websocket(port, host="localhost", connect_host="127.0.0.1", secure=False):
    key = base64.b64encode(secrets.token_bytes(16)).decode()
    expected = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
    with socket.create_connection((connect_host, port), timeout=8) as raw:
        connection = ssl.create_default_context().wrap_socket(raw, server_hostname=host) if secure else raw
        try:
            return websocket_handshake(connection, host, port, key, expected)
        finally:
            if secure:
                connection.close()


def websocket_handshake(connection, host, port, key, expected):
    authority = host if port in (80, 443) else f"{host}:{port}"
    connection.sendall((
        "GET /notifications/anonymous-hub?token=buckyos-vaultwarden-lab HTTP/1.1\r\n"
        f"Host: {authority}\r\nConnection: Upgrade\r\nUpgrade: websocket\r\n"
        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
    ).encode())
    received = b""
    while b"\r\n\r\n" not in received:
        chunk = connection.recv(4096)
        if not chunk or len(received) > 65536:
            raise RuntimeError("incomplete WebSocket upgrade response")
        received += chunk
    head, remaining = received.split(b"\r\n\r\n", 1)
    lines = head.decode().split("\r\n")
    if lines[0].split()[1] != "101":
        raise RuntimeError(f"WebSocket upgrade: {lines[0]}")
    headers = dict(line.split(":", 1) for line in lines[1:])
    normalized = {k.lower(): v.strip() for k, v in headers.items()}
    if normalized.get("sec-websocket-accept") != expected:
        raise RuntimeError("incorrect WebSocket accept header")
    payload = b'{"protocol":"messagepack","version":1}\x1e'
    mask = secrets.token_bytes(4)
    masked = bytes(value ^ mask[index % 4] for index, value in enumerate(payload))
    connection.sendall(bytes([0x81, 0x80 | len(payload)]) + mask + masked)
    received = remaining
    while b"{}\x1e" not in received:
        chunk = connection.recv(4096)
        if not chunk or len(received) > 65536:
            raise RuntimeError("missing SignalR handshake reply")
        received += chunk
    return {"upgrade_status": 101, "signalr_handshake": "passed"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", default="local/buckyos-vaultwarden:0.1.1-amd64")
    args = parser.parse_args()
    docker = docker_command()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{secrets.token_hex(3)}"
    name = f"buckyos-vaultwarden-lab-{run_id.lower()}"
    data = ROOT / "runtime" / run_id
    data.mkdir(parents=True, mode=0o700)
    evidence_dir = ROOT / "evidence"
    evidence_dir.mkdir(exist_ok=True)
    report_path = evidence_dir / f"{run_id}-container-smoke.json"
    report = {"timestamp_utc": stamp, "scope": "standalone-loopback-container", "image": args.image,
              "container": name, "data_directory": str(data.relative_to(ROOT)), "checks": {}, "passed": False,
              "not_verified": ["BuckyOS install", "BuckyOS gateway", "TLS", "SN relay", "real clients", "vault account persistence", "Windows"]}

    def run(*command, check=True):
        result = subprocess.run(docker + list(command), text=True, capture_output=True)
        if check and result.returncode:
            raise RuntimeError(f"docker {command[0]}: {result.stderr.strip()}")
        return result

    def start(port):
        run("run", "-d", "--name", name, "--label", "buckyos.experiment=vaultwarden",
            "--user", f"{os.getuid()}:{os.getgid()}", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "-p", f"127.0.0.1:{port}:8080",
            "--mount", f"type=bind,src={data},dst=/buckyos-data",
            "-e", "BUCKYOS_DATA_DIR=/buckyos-data", "-e", f"DOMAIN=http://localhost:{port}", args.image)
        mounts = json.loads(run("inspect", name).stdout)[0]["Mounts"]
        report.setdefault("anonymous_volumes", []).extend(mount["Name"] for mount in mounts if mount["Type"] == "volume")
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            try:
                status, _, body = request(port, "/alive")
                if status == 200 and isinstance(json.loads(body), str):
                    return
            except (OSError, ValueError, http.client.HTTPException):
                pass
            state = json.loads(run("inspect", name).stdout)[0]["State"]
            if not state["Running"]:
                raise RuntimeError(f"container exited with code {state['ExitCode']}")
            time.sleep(0.5)
        raise RuntimeError("Vaultwarden did not become ready within 60 seconds")

    try:
        image_info = json.loads(run("image", "inspect", args.image).stdout)[0]
        report["image_id"] = image_info["Id"]
        report["architecture"] = image_info["Architecture"]
        report["binary_version"] = run("run", "--rm", "--entrypoint", "/vaultwarden", args.image, "--version").stdout.strip()
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        report["loopback_port"] = port
        start(port)
        report["checks"]["ready"] = True
        status, _, body = request(port, "/api/config")
        config = json.loads(body)
        assert status == 200 and config.get("object") == "config", "unexpected API config"
        report["api_compatibility_version"] = config.get("version")
        report["checks"]["api_config"] = True
        status, _, body = request(port, "/")
        assert status == 200 and b"<html" in body.lower(), "Web Vault was not served"
        report["checks"]["web_vault"] = True
        status, headers, _ = request(port, "/api/sync")
        assert status == 401 and not headers.get("Location"), "unauthenticated API must return 401"
        report["checks"]["unauthenticated_sync_401"] = True
        status, _, body = request(port, "/.well-known/apple-app-site-association")
        association = json.loads(body)
        assert status == 200 and "webcredentials" in association, "missing association route"
        report["checks"]["apple_app_site_association"] = True
        report["checks"]["websocket"] = websocket(port)
        run("stop", "--time", "20", name)
        database = data / "db.sqlite3"
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as connection:
            assert connection.execute("PRAGMA quick_check").fetchone()[0] == "ok"
            tables = connection.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
        report["checks"]["sqlite_integrity"] = {"quick_check": "ok", "tables": tables}
        marker = data / "buckyos-lab-persistence.txt"
        marker.write_text(run_id)
        run("rm", "-v", name)
        start(port)
        assert marker.read_text() == run_id and database.is_file()
        report["checks"]["recreated_container_reopens_data"] = True
        report["passed"] = True
    except Exception as error:
        report["error"] = str(error)
        log_path = data / "failure.log"
        log_path.write_text(run("logs", "--tail", "100", name, check=False).stdout)
        report["private_failure_log"] = str(log_path.relative_to(ROOT))
    finally:
        cleanup = run("rm", "-f", "-v", name, check=False)
        report["container_removed"] = cleanup.returncode == 0 or "No such container" in cleanup.stderr
        volume_results = [run("volume", "inspect", volume, check=False) for volume in report.get("anonymous_volumes", [])]
        report["anonymous_volumes_removed"] = all(result.returncode != 0 and "no such volume" in result.stderr.lower() for result in volume_results)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        print(f"Evidence: {report_path}")
    return 0 if report["passed"] and report["container_removed"] and report["anonymous_volumes_removed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
