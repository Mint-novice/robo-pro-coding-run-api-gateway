"""Optional, loopback-only bridge for the rendered Blockly workspaces."""
from __future__ import annotations

import json
import os
import time
from contextlib import closing, contextmanager
from importlib.resources import files
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler

from .project import ProjectError


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ProjectError("Unexpected redirect from local DevTools")


def target(pages, port):
    matches = []
    for page in pages:
        url = urlsplit(page.get("url", ""))
        if (page.get("type") == "page" and url.scheme == "file"
                and "/app.asar/client/www/" in url.path
                and "ROBO Pro Coding" in page.get("title", "")):
            matches.append(page)
    if len(matches) != 1:
        raise ProjectError("Expected exactly one ROBO Pro Coding page")
    address = matches[0]["webSocketDebuggerUrl"]
    if not address.startswith(f"ws://127.0.0.1:{port}/devtools/page/"):
        raise ProjectError("Expected a loopback page socket")
    return address


@contextmanager
def session(port):
    try:
        import websocket
    except ImportError as exc:
        raise ProjectError('Install the live extra: pip install -e ".[live]"') from exc
    try:
        opener = build_opener(ProxyHandler({}), NoRedirect())
        with opener.open(f"http://127.0.0.1:{port}/json/list", timeout=4) as response:
            address = target(json.load(response), port)
        script = files("ftgateway.data").joinpath("live.js").read_text(encoding="utf8")
        with closing(websocket.create_connection(address, timeout=6, suppress_origin=True,
                                         http_no_proxy=["127.0.0.1"])) as ws:
            def call(action="read", **args):
                data = json.dumps(dict(action=action, **args))
                params = {"expression": f"{script}({data})", "returnByValue": True}
                ws.send(json.dumps(dict(id=1, method="Runtime.evaluate", params=params)))
                while True:
                    message = json.loads(ws.recv())
                    if message.get("id") == 1:
                        break
                if "error" in message:
                    raise ProjectError(message["error"]["message"])
                result = message["result"]["result"]
                if "value" not in result:
                    raise ProjectError(result.get("description", "Renderer error").splitlines()[0])
                return result["value"]
            yield call
    except (OSError, ValueError, KeyError, websocket.WebSocketException) as exc:
        raise ProjectError(f"Live bridge on port {port}: {exc}") from exc


def write_field(call, action, workspace, block, field, expect, value):
    args = dict(workspace=workspace, block=block, field=field, expect=expect)
    if action == "restore":
        records = json.loads(Path(value).read_text(encoding="utf8"))
        record = next((r for r in records if r["id"] == workspace), None)
        if not record:
            raise ProjectError("Snapshot is from a different workspace")
        return call(action, xml=record["xml"], **args)
    return call(action, value=value, **args)


def run(args):
    if args.command == "mcp":
        from .server import serve
        serve(args.port, args.allow_edit)
        return 0
    try:
        with session(args.port) as call:
            if args.action in ("edit", "restore"):
                result = write_field(call, args.action, args.workspace, args.block,
                                     args.field, args.expect, args.value)
                print(json.dumps(result, ensure_ascii=False))
                return 0
            previous = None
            while True:
                records = call()
                if args.action == "snapshot":
                    if not records:
                        raise ProjectError("Open a Blockly project first")
                    with Path(args.out).open("x", encoding="utf8") as fp:
                        json.dump(records, fp, ensure_ascii=False, indent=2)
                    return 0
                if records != previous:
                    print(json.dumps(records, ensure_ascii=False), flush=True)
                    previous = records
                if args.action != "watch":
                    return 0
                time.sleep(0.4)
    except KeyboardInterrupt:
        return 0


def register(sub):
    for name in ("live", "mcp"):
        parser = sub.add_parser(name, help="Local Blockly " + name + " bridge")
        parser.add_argument("--port", type=int, default=os.getenv("CDP_PORT", "9334"))
        parser.set_defaults(func=run)
        if name == "mcp":
            parser.add_argument("--allow-edit", action="store_true")
            continue
        actions = parser.add_subparsers(dest="action", required=True)
        actions.add_parser("read")
        actions.add_parser("watch")
        actions.add_parser("snapshot").add_argument("out")
        for op in ("edit", "restore"):
            cmd = actions.add_parser(op)
            for key in ("workspace", "block", "field", "expect"):
                cmd.add_argument("--" + key, required=True)
            cmd.add_argument("--value" if op == "edit" else "--from", dest="value", required=True)
