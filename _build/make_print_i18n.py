# -*- coding: utf-8 -*-
"""
把 _build/print/*.html 翻成 en / tw / ja，供 Chrome 打印成各语言 PDF。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lxml import html as LH
import i18n

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRINT = os.path.join(ROOT, "_build", "print")

TABLE = dict(i18n.EN_JA)
TABLE.update(i18n.EN_JA_PRINT)
KEYS = sorted(TABLE.keys(), key=len, reverse=True)
CJK_CHARS = "".join(TABLE.keys())


def tr(text, idx):
    core = "".join(text.split())
    hit = TABLE.get(core)
    if hit:
        return hit[idx]
    out = core
    for k in KEYS:
        if k != core and k in out:
            out = out.replace(k, TABLE[k][idx])
    return out


def convert(src, lang):
    if lang == "tw":
        return i18n.to_traditional(src)

    doc = LH.fromstring(src)
    idx = 0 if lang == "en" else 1
    for el in doc.iter():
        if not isinstance(el.tag, str):
            continue
        if el.text and any("\u4e00" <= c <= "\u9fff" for c in el.text):
            el.text = tr(el.text, idx)
        if el.tail and any("\u4e00" <= c <= "\u9fff" for c in el.tail):
            el.tail = tr(el.tail, idx)
        for a in ("alt", "title", "placeholder"):
            v = el.get(a)
            if v and any("\u4e00" <= c <= "\u9fff" for c in v):
                el.set(a, tr(v, idx))
    if lang == "ja":
        out = LH.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>")
        return out.replace("平台", "プラットフォーム")
    if lang == "en":
        doc.set("lang", "en")
    elif lang == "ja":
        doc.set("lang", "ja")
    return LH.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>")


def main():
    names = [f[:-5] for f in os.listdir(PRINT) if f.endswith(".html")]
    for lang in ("en", "tw", "ja"):
        out_dir = os.path.join(PRINT, lang)
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            src = open(os.path.join(PRINT, name + ".html"), encoding="utf-8").read()
            out = convert(src, lang)
            with open(os.path.join(out_dir, name + ".html"), "w", encoding="utf-8", newline="\n") as f:
                f.write(out)
        print("%s: %d 份打印模板" % (lang, len(names)))


if __name__ == "__main__":
    main()
