#!/usr/bin/env python3
import argparse
import datetime
import http.client
import json
import ssl

from smoke import websocket

parser = argparse.ArgumentParser()
parser.add_argument("--host", required=True)
parser.add_argument("--connect")
parser.add_argument("--port", type=int, default=443)
parser.add_argument("--plain", action="store_true")
parser.add_argument("--label", required=True)
args = parser.parse_args()
target = args.connect or args.host
report = {"timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
          "scope": "installed-application-endpoint", "route": args.label,
          "tls_required": not args.plain, "checks": {}}
paths = ["/alive", "/api/config", "/", "/api/sync", "/.well-known/apple-app-site-association"]
for path in paths:
    conn = http.client.HTTPConnection(target, args.port, timeout=10)
    try:
        conn.connect()
        if not args.plain:
            conn.sock = ssl.create_default_context().wrap_socket(conn.sock, server_hostname=args.host)
        conn.request("GET", path, headers={"Host": args.host})
        response = conn.getresponse()
        body = response.read(2 * 1024 * 1024)
        item = {"status": response.status, "content_type": response.getheader("Content-Type"),
                "redirected": bool(response.getheader("Location"))}
        try:
            data = json.loads(body)
        except (ValueError, UnicodeDecodeError):
            data = None
        if path == "/api/config":
            item["passed"] = response.status == 200 and isinstance(data, dict) and data.get("object") == "config"
        elif path == "/":
            item["passed"] = response.status == 200 and b"<html" in body.lower()
        elif path == "/api/sync":
            item["passed"] = response.status == 401 and not item["redirected"]
        elif path.startswith("/.well-known/"):
            item["passed"] = response.status == 200 and isinstance(data, dict) and "webcredentials" in data
        else:
            item["passed"] = response.status == 200 and isinstance(data, str)
        report["checks"][path] = item
    except Exception as error:
        report["checks"][path] = {"passed": False, "error_type": type(error).__name__}
    finally:
        conn.close()
try:
    report["checks"]["websocket"] = {"passed": True, **websocket(args.port, args.host, target, not args.plain)}
except Exception as error:
    report["checks"]["websocket"] = {"passed": False, "error_type": type(error).__name__}
report["core_passed"] = all(v["passed"] for k, v in report["checks"].items() if not k.startswith("/.well-known/"))
report["all_passed"] = all(v["passed"] for v in report["checks"].values())
report["not_verified"] = ["account login and sync", "attachments", "long-lived reconnect", "mobile push"]
print(json.dumps(report, indent=2))
