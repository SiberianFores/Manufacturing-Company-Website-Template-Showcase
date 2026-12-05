# -*- coding: utf-8 -*-
"""
Cloudflare Pages Direct Upload（按 wrangler 的真实流程）

1) POST /accounts/{a}/pages/projects/{p}/deployments  (JSON: branch + manifest)
   -> 返回 jwt + missing
2) POST /accounts/{a}/pages/assets/upload  (JSON 数组，Bearer <jwt>，value 为 base64)
3) POST /accounts/{a}/pages/assets/upsert-hashes
4) 轮询部署状态

用法：set CF_TOKEN/CF_ACCOUNT 后
  python deploy3.py <project> <site_dir>
"""

import base64
import hashlib
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

API = "https://api.cloudflare.com/client/v4"
BATCH_FILES = 3
BATCH_BYTES = 600_000


def call(method, url, token, payload=None, kind="json", tries=9):
    data, ctype = None, None
    if payload is not None:
        if kind == "json":
            data = json.dumps(payload).encode()
            ctype = "application/json"
        else:
            data, ctype = payload
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", "Bearer " + token)
        if ctype:
            req.add_header("Content-Type", ctype)
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            return {"success": False, "_http": e.code, "_body": body[:800]}
        except Exception as e:
            last = e
            time.sleep(2 + 2 * i)
    return {"success": False, "_http": 0, "_body": str(last)}


def multipart_text(fields):
    b = "----fezn" + uuid.uuid4().hex
    out = bytearray()
    for k, v in fields:
        out += ("--%s\r\n" % b).encode()
        out += ('Content-Disposition: form-data; name="%s"\r\n\r\n' % k).encode()
        out += v.encode("utf-8") + b"\r\n"
    out += ("--%s--\r\n" % b).encode()
    return bytes(out), "multipart/form-data; boundary=" + b


def collect(site):
    site = os.path.abspath(site)
    out = []
    for root, dirs, files in os.walk(site):
        dirs[:] = [d for d in dirs if d != "_build"]
        for name in files:
            if name.endswith(".zip"):
                continue
            full = os.path.join(root, name)
            rel = "/" + os.path.relpath(full, site).replace(os.sep, "/")
            blob = open(full, "rb").read()
            out.append({
                "rel": rel,
                "hash": hashlib.sha256(blob).hexdigest(),
                "blob": blob,
                "ctype": mimetypes.guess_type(full)[0] or "application/octet-stream",
            })
    return out


def main():
    if len(sys.argv) < 3:
        raise SystemExit("usage: deploy3.py <project> <site_dir>")
    project, site = sys.argv[1], sys.argv[2]
    token = os.environ["CF_TOKEN"]
    account = os.environ["CF_ACCOUNT"]
    base = "%s/accounts/%s" % (API, account)
    proj = "%s/pages/projects/%s" % (base, project)

    items = collect(site)
    manifest = {it["rel"]: it["hash"] for it in items}
    total = sum(len(it["blob"]) for it in items)
    print("files: %d, %.2f MB" % (len(items), total / 1024 / 1024))

    # 1. 取上传用 JWT
    tok = call("GET", proj + "/upload-token", token)
    if not tok.get("success"):
        print(tok.get("_body") or json.dumps(tok, ensure_ascii=False)[:500])
        raise SystemExit("upload-token failed")
    jwt = tok["result"]["jwt"]
    print("upload-token: ok")

    # 2. 上传资产（JWT + base64 JSON，分批，自动换 token，断点续传）
    uniq = {}
    for it in items:
        uniq.setdefault(it["hash"], it)

    state_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".uploaded.json")
    done_hashes = set()
    if os.path.exists(state_path):
        try:
            done_hashes = set(json.load(open(state_path)))
        except Exception:
            done_hashes = set()

    queue = [f for f in sorted(uniq.values(), key=lambda x: -len(x["blob"]))
             if f["hash"] not in done_hashes]
    print("to upload: %d (already done %d)" % (len(queue), len(done_hashes)))

    def fresh_jwt():
        t = call("GET", proj + "/upload-token", token)
        if not t.get("success"):
            raise SystemExit("upload-token failed")
        return t["result"]["jwt"]

    idx = done = 0
    while idx < len(queue):
        batch, size = [], 0
        while idx < len(queue) and len(batch) < BATCH_FILES:
            it = queue[idx]
            if batch and size + len(it["blob"]) > BATCH_BYTES:
                break
            batch.append(it)
            size += len(it["blob"])
            idx += 1

        payload = [{
            "key": it["hash"],
            "value": base64.b64encode(it["blob"]).decode(),
            "metadata": {"contentType": it["ctype"]},
            "base64": True,
        } for it in batch]

        ok = False
        for attempt in range(3):
            r = call("POST", API + "/pages/assets/upload", jwt, payload, tries=4)
            if r.get("success"):
                ok = True
                break
            body = (r.get("_body") or "")
            print("  batch failed (%s), refreshing jwt" % body[:60].replace("\n", " "))
            jwt = fresh_jwt()
        if not ok:
            raise SystemExit("asset upload failed after retries")

        for it in batch:
            done_hashes.add(it["hash"])
        json.dump(sorted(done_hashes), open(state_path, "w"))
        done += len(batch)
        print("  uploaded %d/%d files" % (done, len(queue)))
        time.sleep(0.2)

    # 3. 建部署
    body, ctype = multipart_text([("branch", "main"), ("manifest", json.dumps(manifest))])
    res = call("POST", proj + "/deployments", token, (body, ctype), kind="raw")
    if not res.get("success"):
        print(res.get("_body") or json.dumps(res, ensure_ascii=False)[:600])
        raise SystemExit("create deployment failed")
    dep = res["result"]
    dep_id = dep["id"]
    print("deployment:", dep_id[:8], "| missing:", len(dep.get("missing") or []))

    # 4. 等部署完成
    stage = ""
    for _ in range(40):
        time.sleep(3)
        d = call("GET", "%s/pages/projects/%s/deployments/%s" % (base, project, dep_id), token)
        if not d.get("success"):
            continue
        stage = (d["result"].get("latest_stage") or {}).get("name", "")
        if stage in ("deploy", "success"):
            break
    print("\nDEPLOYED  stage=%s" % stage)
    print("  prod : https://%s.pages.dev/" % project)


if __name__ == "__main__":
    main()
