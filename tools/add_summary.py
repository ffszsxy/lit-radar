#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把一篇精读条目合并进 summaries.json（幂等，按 DOI 覆盖）。
用法：python3 tools/add_summary.py <entry.json>
entry.json 形如：
  {"doi": "10.xxxx/xxxx", "read_at": "2026-12-01", "depth": "全文精读",
   "sections": [ {no,title,text}, ..., {no,title,list:[...]} ]}
"""
import json, os, sys, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUM = os.path.join(BASE, "summaries.json")

def main():
    entry = json.load(open(sys.argv[1], encoding="utf-8"))
    doi = entry["doi"].strip().lower()
    with open(SUM, encoding="utf-8") as f:
        data = json.load(f)
    data[doi] = {
        "read_at": entry.get("read_at") or datetime.date.today().isoformat(),
        "depth": entry.get("depth", "全文精读"),
        "sections": entry["sections"],
    }
    with open(SUM, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"已合并 {doi}；当前精读 {len(data)} 篇")

if __name__ == "__main__":
    main()
