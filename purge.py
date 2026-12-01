# -*- coding: utf-8 -*-
"""
清理已精读论文的本地全文：删除 fulltext/ 下对应的 .pdf 与 .txt，
并从 index.json 里移除条目。页面只保留摘要 + 原文链接，不再依赖本地文件。

用法：
    python3 purge.py --dry-run     # 只看会删哪些，不动手
    python3 purge.py               # 真正删除

匹配规则：index.json 里的 slug 是 DOI 的变形（"/" 与 "." 换成 "-"），
所以用 DOI 的前缀匹配即可，不依赖索引里是否记录了 DOI。
"""

import argparse
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
FT_DIR = os.path.join(BASE, "fulltext")
INDEX = os.path.join(FT_DIR, "index.json")
SUMMARIES = os.path.join(BASE, "summaries.json")


def doi_to_slug_prefix(doi):
    return doi.strip().lower().replace("/", "-").replace(".", "-")


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="只报告，不删除")
    args = ap.parse_args()

    if not os.path.exists(SUMMARIES) or not os.path.exists(INDEX):
        print("缺少 summaries.json 或 fulltext/index.json，无需清理。")
        return

    done = {d.strip().lower() for d in json.load(open(SUMMARIES, encoding="utf-8"))}
    index = json.load(open(INDEX, encoding="utf-8")) if os.path.exists(INDEX) else []
    prefixes = {doi_to_slug_prefix(d) for d in done}

    def matches(slug):
        s = (slug or "").lower()
        return any(s.startswith(p) for p in prefixes)

    # 直接按精读 DOI 前缀扫描目录下全部 pdf/txt，不依赖 index.json 是否收录
    import glob
    dropped_files = 0
    freed = 0
    removed = []
    for ext in (".pdf", ".txt"):
        for f in glob.glob(os.path.join(FT_DIR, "*" + ext)):
            slug = os.path.splitext(os.path.basename(f))[0]
            if matches(slug):
                freed += os.path.getsize(f)
                dropped_files += 1
                removed.append(slug)
                if not args.dry_run:
                    os.remove(f)

    # index.json 同步移除已精读条目
    keep = [item for item in index if not matches(item.get("slug", ""))]
    if not args.dry_run and os.path.exists(INDEX):
        json.dump(keep, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    verb = "将删除" if args.dry_run else "已删除"
    print(f"{verb} {len(done)} 篇已精读论文对应的本地文件，共 {dropped_files} 个文件，释放 {human(freed)}")
    if args.dry_run:
        for slug in removed[:8]:
            print("  -", slug[:70])
        if len(removed) > 8:
            print(f"  … 另有 {len(removed) - 8} 个文件")
        print("（这是 dry-run，未改动任何文件；去掉 --dry-run 才真正删除）")
    else:
        print(f"index.json 保留 {len(keep)} 条待读全文")


if __name__ == "__main__":
    main()
