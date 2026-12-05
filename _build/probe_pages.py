# -*- coding: utf-8 -*-
"""探测 Pages 部署接口的 multipart 字段格式：哪种能真的把文件放上去。"""

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

API = "https://api.cloudflare.com/client/v4"
TOKEN = os.environ["CF_TOKEN"]
ACC = os.environ["CF_ACCOUNT"]
PROJ = "fezn-probe"
HTML = b"<!doctype html><meta charset=utf-8><title>PROBE</title><h1>PROBE-OK</h1>"
HASH = hashlib.sha256(HTML).hexdigest()


def req(method, url, data=None, ctype=None, tries=5):
    last = None
    for i in range(tries):
        r = urllib.request.Request(url, data=data, method=method)
        r.add_header("Authorization", "Bearer " + TOKEN)
        if ctype:
            r.add_header("Content-Type", ctype)
        try:
            with urllib.request.urlopen(r, timeout=180) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            return {"_http": e.code, "_body": body[:600]}
        except Exception as e:
            last = e
            print("   retry %d/%d %s" % (i + 1, tries, type(e).__name__))
            time.sleep(2 + 2 * i)
    return {"_http": 0, "_body": str(last)}


def multipart(fields, files):
    b = "----probe" + uuid.uuid4().hex
    out = bytearray()
    for k, v in fields:
        out += ("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode()
    for name, filename, blob, ctype in files:
        out += ("--%s\r\n" % b).encode()
        out += ('Content-Disposition: form-data; name="%s"; filename="%s"\r\n' % (name, filename)).encode()
        out += ("Content-Type: %s\r\n\r\n" % ctype).encode()
        out += blob + b"\r\n"
    out += ("--%s--\r\n" % b).encode()
    return bytes(out), "multipart/form-data; boundary=" + b


base = "%s/accounts/%s/pages/projects" % (API, ACC)
# 确保项目
info = req("GET", "%s/%s" % (base, PROJ))
if info.get("_http") == 404:
    req("POST", base, json.dumps({"name": PROJ, "production_branch": "main"}).encode(), "application/json")

variants = {
    "A_leading_slash": ("/index.html", {"/index.html": HASH}),
    "B_no_slash": ("index.html", {"index.html": HASH}),
    "C_hash_key": (HASH, {"/index.html": HASH}),
}

for label, (part_name, manifest) in variants.items():
    body, ctype = multipart(
        [("branch", "main"), ("manifest", json.dumps(manifest))],
        [(part_name, "index.html", HTML, "text/html")],
    )
    res = req("POST", "%s/%s/deployments" % (base, PROJ), body, ctype)
    if res.get("_http"):
        print(label, "-> HTTP", res["_http"], res["_body"][:200].replace("\n", " "))
        continue
    d = res["result"]
    url = d.get("url", "")
    time.sleep(6)
    ok = "?"
    try:
        with urllib.request.urlopen(url + "/", timeout=30) as r:
            txt = r.read().decode("utf-8", "replace")
            ok = "YES" if "PROBE-OK" in txt else "200-but-empty"
    except Exception as e:
        ok = "ERR " + type(e).__name__
    print("%-16s -> deploy %s  missing=%s  fetch=%s" % (label, d.get("id")[:8], len(d.get("missing") or []), ok))
