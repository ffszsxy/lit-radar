#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精读层引擎：把论文全文弄到本地并抽成纯文本
==========================================

两种取全文的通道：

  A. 开放获取（自动）：论文元数据里的 OA 链接指向 PDF 时，直接下载。
     覆盖约 60-70% 的论文，全程自动。

  B. 付费墙（半自动）：不做批量爬取。用户在浏览器里经南大 CARSI 登录后
     逐篇下载 PDF，拖进 inbox/ 目录，本脚本统一抽取。
     这样既不违反出版社条款，也不会触发图书馆的异常下载告警。

抽出的文本写到 fulltext/<slug>.txt，供 8 部分精读使用。

用法：
    python3 deep_read.py --auto --limit 20     # 自动下载前 20 篇 OA 论文
    python3 deep_read.py --inbox               # 处理 inbox/ 里手动放入的 PDF
"""

import argparse
import json
import os
import re
import sys
import urllib.request

import fitz  # PyMuPDF

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
FT_DIR = os.path.join(BASE, "fulltext")
INBOX_DIR = os.path.join(BASE, "inbox")


def slugify(s, n=40):
    s = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fa5]+", "-", (s or "")).strip("-")
    return s[:n] or "untitled"


def download_pdf(url, dest, timeout=45):
    """下载 PDF 到 dest。成功返回 True。"""
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "Accept": "application/pdf,*/*",
        })
        with urllib.request.urlopen(req, timeout=timeout) as r:
            ctype = (r.headers.get("Content-Type") or "").lower()
            body = r.read()
        # 有些 OA 链接返回的是 HTML 落地页而不是 PDF，需要识别并跳过
        if not body.startswith(b"%PDF") and "pdf" not in ctype:
            return False
        with open(dest, "wb") as f:
            f.write(body)
        return True
    except Exception as e:
        print(f"    下载失败: {type(e).__name__}")
        return False


def extract_text(pdf_path, max_chars=120000):
    """用 PyMuPDF 抽正文。保留换行结构，便于后续按章节切分。"""
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f"    打开失败: {e}")
        return ""
    parts = []
    total = 0
    for page in doc:
        t = page.get_text("text")
        if not t:
            continue
        parts.append(t)
        total += len(t)
        if total > max_chars:
            break
    doc.close()
    raw = "\n".join(parts)
    # 清理：合并被硬换行切断的短行，但保留明显段落边界
    raw = re.sub(r"[ \t]+", " ", raw)
    raw = re.sub(r"\n{3,}", "\n\n", raw)
    return raw


def save_text(slug, text, meta_row):
    os.makedirs(FT_DIR, exist_ok=True)
    path = os.path.join(FT_DIR, slug + ".txt")
    with open(path, "w", encoding="utf-8") as f:
        # 顶部写一段来源信息，方便回溯这篇到底是从哪来的
        f.write(f"# SOURCE\n标题: {meta_row.get('title')}\n期刊: {meta_row.get('journal')}\n")
        f.write(f"日期: {meta_row.get('date')}\nDOI: {meta_row.get('doi')}\n")
        f.write(f"作者: {', '.join(meta_row.get('authors') or [])}\n")
        f.write(f"摘要: {meta_row.get('abstract','')}\n\n# FULLTEXT\n")
        f.write(text)
    return path


def run_auto(limit):
    with open(os.path.join(DATA_DIR, "papers.json"), encoding="utf-8") as f:
        papers = json.load(f)

    # 只挑 OA 且给出了可用 PDF 链接的
    cands = [p for p in papers if p.get("is_oa") and p.get("oa_url") and p["oa_url"].endswith(".pdf")]
    if not cands:
        cands = [p for p in papers if p.get("is_oa") and p.get("oa_url")]
    print(f"候选 OA 论文 {len(cands)} 篇，尝试下载前 {limit} 篇\n")

    ok = 0
    index = []
    for i, p in enumerate(cands[:limit], 1):
        slug = slugify(p.get("doi") or p.get("id")) + "-" + slugify(p["title"], 24)
        txt_path = os.path.join(FT_DIR, slug + ".txt")
        if os.path.exists(txt_path):
            print(f"[{i}] 已存在，跳过 {p['title'][:50]}")
            ok += 1
            index.append({"slug": slug, "title": p["title"]})
            continue

        print(f"[{i}] {p['title'][:60]}")
        pdf_path = os.path.join(FT_DIR, slug + ".pdf")
        if not download_pdf(p["oa_url"], pdf_path):
            continue
        text = extract_text(pdf_path)
        if len(text) < 2000:
            print(f"    文本过短（{len(text)} 字符），可能不是正文，跳过")
            os.remove(pdf_path) if os.path.exists(pdf_path) else None
            continue
        save_text(slug, text, p)
        print(f"    抽取成功 {len(text)} 字符")
        ok += 1
        index.append({"slug": slug, "title": p["title"], "journal": p["journal"],
                      "doi": p["doi"], "chars": len(text)})

    with open(os.path.join(FT_DIR, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    print(f"\n完成：{ok} 篇全文已抽取到 fulltext/")


def run_inbox():
    os.makedirs(INBOX_DIR, exist_ok=True)
    pdfs = [f for f in os.listdir(INBOX_DIR) if f.lower().endswith(".pdf")]
    if not pdfs:
        print(f"inbox/ 里没有 PDF。请把下载好的论文 PDF 放进：{INBOX_DIR}")
        return
    for name in pdfs:
        src = os.path.join(INBOX_DIR, name)
        slug = slugify(os.path.splitext(name)[0], 50)
        text = extract_text(src)
        save_text(slug, text, {"title": name})
        print(f"{name} -> fulltext/{slug}.txt  ({len(text)} 字符)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--inbox", action="store_true")
    ap.add_argument("--limit", type=int, default=15)
    args = ap.parse_args()

    os.makedirs(FT_DIR, exist_ok=True)
    if args.inbox:
        run_inbox()
    elif args.auto:
        run_auto(args.limit)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
