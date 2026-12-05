# -*- coding: utf-8 -*-
"""
把静态站点上传到 Cloudflare Pages（Direct Upload，两步法）

1) 先按 sha256 把文件上传到 /pages/assets/upload（分批，字段名 = 哈希）
2) 再用 JSON manifest 建部署 /pages/projects/{p}/deployments

用法：
  set CF_TOKEN / CF_ACCOUNT
  python deploy_pages2.py <project> <site_dir>
"""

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
BATCH_SIZE = 8
BATCH_BYTES = 1_800_000


def request(method, url, token, data=None, content_type=None, retries=4):
    last = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", "Bearer " + token)
        if content_type:
            req.add_header("Content-Type", content_type)
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            raise SystemExit("HTTP %s %s\n%s" % (e.code, url, raw[:1500]))
        except Exception as e:
            last = e
            print("    retry %d/%d (%s)" % (attempt, retries, type(e).__name__))
            time.sleep(2 * attempt)
    raise SystemExit("request failed: %s" % last)


def multipart(parts):
    """parts: [(field_name, filename, bytes, content_type)]"""
    boundary = "----fezn" + uuid.uuid4().hex
    body = bytearray()
    for name, filename, blob, ctype in parts:
        body += ("--%s\r\n" % boundary).encode()
        body += ('Content-Disposition: form-data; name="%s"; filename="%s"\r\n'
                 % (name, filename)).encode()
        body += ("Content-Type: %s\r\n\r\n" % ctype).encode()
        body += blob
        body += b"\r\n"
    body += ("--%s--\r\n" % boundary).encode()
    return bytes(body), "multipart/form-data; boundary=" + boundary


def collect(site):
    site = os.path.abspath(site)
    items = []
    for root, dirs, files in os.walk(site):
        dirs[:] = [d for d in dirs if d != "_build"]
        for name in files:
            if name.endswith(".zip"):
                continue
            full = os.path.join(root, name)
            rel = "/" + os.path.relpath(full, site).replace(os.sep, "/")
            with open(full, "rb") as f:
                blob = f.read()
            items.append({
                "rel": rel,
                "name": name,
                "hash": hashlib.sha256(blob).hexdigest(),
                "blob": blob,
                "ctype": mimetypes.guess_type(full)[0] or "application/octet-stream",
            })
    return items


def main():
    if len(sys.argv) < 3:
        raise SystemExit("usage: deploy_pages2.py <project> <site_dir>")
    project, site = sys.argv[1], sys.argv[2]
    token = os.environ.get("CF_TOKEN")
    account = os.environ.get("CF_ACCOUNT")
    if not token or not account:
        raise SystemExit("set CF_TOKEN and CF_ACCOUNT")

    base = "%s/accounts/%s/pages/projects" % (API, account)
    proj_url = "%s/%s" % (base, project)

    # 1. 项目
    try:
        info = request("GET", proj_url, token)
        print("project:", info["result"]["name"], info["result"]["subdomain"])
    except SystemExit as e:
        if "HTTP 404" not in str(e):
            raise
        created = request("POST", base, token,
                          json.dumps({"name": project, "production_branch": "main"}).encode(),
                          "application/json")
        print("project created:", created["result"]["name"])

    # 2. 读文件，按哈希去重
    items = collect(site)
    uniq = {}
    for it in items:
        uniq.setdefault(it["hash"], it)
    total = sum(len(it["blob"]) for it in uniq.values())
    print("files: %d (%d unique), %.2f MB" % (len(items), len(uniq), total / 1024 / 1024))

    # 3. 分批上传资产（字段名 = 哈希）
    pending = list(uniq.values())
    done = 0
    while pending:
        batch, size, rest = [], 0, []
        for it in pending:
            if batch and (len(batch) >= BATCH_SIZE or size + len(it["blob"]) > BATCH_BYTES):
                rest.append(it)
                continue
            batch.append(it)
            size += len(it["blob"])
        body, ctype = multipart([(it["hash"], it["name"], it["blob"], it["ctype"]) for it in batch])
        res = request("POST", "%s/accounts/%s/pages/assets/upload" % (API, account),
                      token, body, ctype)
        if not res.get("success", True):
            print(json.dumps(res, ensure_ascii=False)[:600])
            raise SystemExit("asset upload failed")
        done += len(batch)
        print("  uploaded %d/%d (%.0f%%)" % (done, len(uniq), 100.0 * done / len(uniq)))
        pending = rest

    # 4. 建部署（JSON manifest）
    manifest = {it["rel"]: it["hash"] for it in items}
    payload = json.dumps({"branch": "main", "manifest": manifest}).encode()
    res = request("POST", proj_url + "/deployments", token, payload, "application/json")
    if not res.get("success"):
        print(json.dumps(res.get("errors"), ensure_ascii=False, indent=2)[:800])
        raise SystemExit("deploy failed")

    r = res["result"]
    missing = r.get("missing") or []
    print("\nDEPLOY created")
    print("  id      :", r.get("id"))
    print("  url     :", r.get("url"))
    print("  stage   :", (r.get("latest_stage") or {}).get("name"))
    print("  missing :", len(missing))
    print("  prod    : https://%s.pages.dev/" % project)
    if missing:
        raise SystemExit("%d assets still missing" % len(missing))


if __name__ == "__main__":
    main()
