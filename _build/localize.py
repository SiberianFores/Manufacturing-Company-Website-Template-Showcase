# -*- coding: utf-8 -*-
"""
把 build.py 生成的简体页面，派生出发 /en/ /tw/ /ja/ 三个语言版本。

- 英文 / 日文：按 i18n.PAIRS 逐条替换文本节点与属性
- 繁體：词级修正 + 单字映射
- 同时改写资源相对路径、下载链接、语言切换器、<html lang>、hreflang
- 未命中翻译的中文会被统计出来，便于补词条
"""

import os
import re
import sys
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lxml import html as LH
import i18n

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ("zh", "tw", "en", "ja")
NAMES = {"zh": "简体中文", "tw": "繁體中文", "en": "English", "ja": "日本語"}
NAMES_TW = {"zh": "簡體中文", "tw": "繁體中文", "en": "English", "ja": "日本語"}
HTML_LANG = {"zh": "zh-CN", "tw": "zh-Hant", "en": "en", "ja": "ja"}
ATTRS = ("alt", "placeholder", "title", "aria-label", "content", "value", "data-alt", "data-cap")

CJK = re.compile(r"[\u4e00-\u9fff]")


def norm(s):
    return "".join(s.split())


# 长词优先，避免 "钢格板" 抢先吃掉 "钢格板产品手册"
KEYS = sorted(i18n.EN_JA.keys(), key=len, reverse=True)


def translate_text(s, idx, missing):
    lead = s[:1].isspace()
    trail = s[-1:].isspace()
    core = norm(s)
    if not core:
        return s
    hit = i18n.EN_JA.get(core)
    if hit:
        out = hit[idx]
        return (" " if lead else "") + out + (" " if trail else "")
    out = core
    for k in KEYS:
        if k != core and k in out:
            out = out.replace(k, i18n.EN_JA[k][idx])
    if CJK.search(out):
        missing.append(core)
    return (" " if lead else "") + out + (" " if trail else "")


def localize_html(src_html, lang, page):
    """返回该语言版本的 HTML 字符串"""
    if lang == "zh":
        out = src_html
    else:
        doc = LH.fromstring(src_html)

        # 文本节点与属性
        missing = []
        for el in doc.iter():
            if not isinstance(el.tag, str):
                continue
            if el.text and CJK.search(el.text):
                el.text = translate_text(el.text, 0 if lang == "en" else 1, missing) \
                    if lang in ("en", "ja") else i18n.to_traditional(el.text)
            if el.tail and CJK.search(el.tail):
                el.tail = translate_text(el.tail, 0 if lang == "en" else 1, missing) \
                    if lang in ("en", "ja") else i18n.to_traditional(el.tail)
            for a in ATTRS:
                v = el.get(a)
                if v and CJK.search(v):
                    if lang in ("en", "ja"):
                        # meta description 等长文本可能只做部分替换
                        el.set(a, translate_text(v, 0 if lang == "en" else 1, missing))
                    else:
                        el.set(a, i18n.to_traditional(v))

        doc.set("lang", HTML_LANG[lang])
        out = LH.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>")
        if missing:
            MISSING.setdefault(lang, []).extend(missing)

    # 资源路径（只有子目录里的语言版本需要 ../）
    if lang != "zh":
        out = out.replace('href="assets/', 'href="../assets/')
        out = out.replace('src="assets/', 'src="../assets/')
        out = out.replace("url('assets/", "url('../assets/")

    # 下载的 PDF 走各语言的目录
    if lang != "zh":
        out = out.replace("../assets/pdf/", "../assets/pdf/%s/" % lang)

    if lang == "ja":
        out = out.replace("平台", "プラットフォーム")

    # 语言切换器
    out = re.sub(
        r'<p class="lang">.*?</p>',
        switcher(lang, page, sub=(lang != "zh")),
        out,
        count=1,
        flags=re.S,
    )

    # hreflang
    out = out.replace(
        "</head>",
        alternates(page, lang) + "</head>",
        1,
    )
    return out


def switcher(lang, page, sub):
    names = NAMES_TW if lang == "tw" else NAMES
    parts = []
    for code in LANGS:
        if code == lang:
            parts.append("<strong>%s</strong>" % names[code])
            continue
        if sub:
            href = ("../%s" % page) if code == "zh" else ("../%s/%s" % (code, page))
        else:
            href = page if code == "zh" else "%s/%s" % (code, page)
        parts.append('<a href="%s" hreflang="%s">%s</a>' % (href, HTML_LANG[code], names[code]))
    return '<p class="lang">' + " &nbsp;|&nbsp; ".join(parts) + "</p>"


def alternates(page, lang):
    sub = lang != "zh"
    rows = []
    for code in LANGS:
        if sub:
            href = ("../%s" % page) if code == "zh" else ("../%s/%s" % (code, page))
        else:
            href = page if code == "zh" else "%s/%s" % (code, page)
        rows.append('<link rel="alternate" hreflang="%s" href="%s">' % (HTML_LANG[code], href))
    rows.append('<link rel="alternate" hreflang="x-default" href="%s">'
                % (page if not sub else "../" + page))
    return "\n".join(rows) + "\n"


MISSING = {}


def main():
    pages = sorted(f for f in os.listdir(ROOT) if f.endswith(".html"))
    if not pages:
        print("没找到页面，先跑 build.py")
        return

    for lang in LANGS:
        if lang == "zh":
            continue
        target = os.path.join(ROOT, lang)
        os.makedirs(target, exist_ok=True)

    count = 0
    for page in pages:
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        for lang in LANGS:
            out = localize_html(src, lang, page)
            path = os.path.join(ROOT, page) if lang == "zh" else os.path.join(ROOT, lang, page)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(out)
            count += 1

    print("写出 %d 个页面（%d 页 × %d 语言）" % (count, len(pages), len(LANGS)))

    for lang, items in MISSING.items():
        uniq = sorted(set(items), key=lambda s: -len(s))
        print("\n[%s] 未命中翻译 %d 条：" % (lang, len(uniq)))
        for s in uniq[:80]:
            print("   ", s[:110])


if __name__ == "__main__":
    main()
