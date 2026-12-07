#!/usr/bin/env python3
"""Minimal Lens Studio MCP client (streamable HTTP JSON-RPC) for THIS project's own instance.

Usage:
  lsmcp.py list                       # list tools
  lsmcp.py call <Tool> '<json args>'  # call a tool, print text result
  lsmcp.py call <Tool> @args.json
Reads the endpoint + bearer from "First Response/.mcp.json" (written by our own Lens Studio
instance). The token is never printed. Every call is appended to evidence/mcp-calls.log
(tool name, arg keys, duration, ok/error) as the MCP usage log.
"""
import json, os, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "First Response")
LOG = os.path.join(ROOT, "evidence", "mcp-calls.log")


def cfg():
    with open(os.path.join(PROJ, ".mcp.json")) as f:
        s = json.load(f)["mcpServers"]["lens-studio"]
    return s["url"], s.get("headers", {})


def post(url, headers, body, sid=None, timeout=600):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    h.update(headers)
    if sid:
        h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        sid2 = r.headers.get("Mcp-Session-Id") or sid
        ctype = r.headers.get("Content-Type", "")
        raw = r.read().decode("utf-8", "replace")
    if not raw.strip():
        return None, sid2
    if "text/event-stream" in ctype:
        msg = None
        for line in raw.splitlines():
            if line.startswith("data:"):
                try:
                    d = json.loads(line[5:].strip())
                    if "id" in d and ("result" in d or "error" in d):
                        msg = d
                except Exception:
                    pass
        return msg, sid2
    return json.loads(raw), sid2


def session():
    url, headers = cfg()
    res, sid = post(url, headers, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26", "capabilities": {},
        "clientInfo": {"name": "first-response-agent", "version": "1.0"}}})
    post(url, headers, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return url, headers, sid


def main():
    a = sys.argv[1:]
    url, headers, sid = session()
    if a[0] == "list":
        res, _ = post(url, headers, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)
        for t in res["result"]["tools"]:
            print(t["name"], "-", (t.get("description") or "").split("\n")[0][:150])
        return
    if a[0] == "schema":
        res, _ = post(url, headers, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)
        for t in res["result"]["tools"]:
            if t["name"] == a[1]:
                print(json.dumps(t, indent=1))
        return
    tool = a[1]
    arg = a[2] if len(a) > 2 else "{}"
    if arg.startswith("@"):
        with open(arg[1:]) as f:
            arg = f.read()
    args = json.loads(arg)
    t0 = time.time()
    res, _ = post(url, headers, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                 "params": {"name": tool, "arguments": args}}, sid)
    dt = time.time() - t0
    ok = res is not None and "error" not in res and not res.get("result", {}).get("isError")
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{tool}\t{','.join(sorted(args.keys()))}\t{dt:.1f}s\t{'ok' if ok else 'ERR'}\n")
    if res is None:
        print("(no response)")
        return
    if "error" in res:
        print("ERROR:", json.dumps(res["error"])[:4000])
        sys.exit(1)
    out = res["result"]
    for c in out.get("content", []):
        if c.get("type") == "text":
            print(c["text"])
        elif c.get("type") == "image":
            import base64
            p = os.environ.get("LSMCP_IMG", "/tmp/lsmcp.png")
            with open(p, "wb") as f:
                f.write(base64.b64decode(c["data"]))
            print("[image saved]", p)
        else:
            print(json.dumps(c)[:2000])
    if out.get("isError"):
        sys.exit(1)


if __name__ == "__main__":
    main()
