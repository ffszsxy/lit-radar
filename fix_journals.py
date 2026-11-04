#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""补全 ISSN 校验失败的期刊：改用标题在 OpenAlex 里检索并人工核对结果。"""

import json
import time
import urllib.parse
import urllib.request

MAILTO = "literature-radar@example.com"

# 待补的两本刊（原 ISSN 在 OpenAlex 查不到，可能为印刷版/新刊 ISSN 未收录）
TARGETS = [
    ("Computational Communication Research", ["compcomm"], "计算传播学旗舰开放获取刊"),
    ("Journal of Social Computing", ["compol", "compcomm"], "计算社会科学交叉刊"),
]


def search(title):
    url = "https://api.openalex.org/sources?" + urllib.parse.urlencode({
        "search": title, "per-page": "5", "mailto": MAILTO,
    })
    req = urllib.request.Request(url, headers={"User-Agent": "LiteratureRadar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8")).get("results", [])


def main():
    with open("journals.json", encoding="utf-8") as f:
        data = json.load(f)

    existing = {j["title"] for j in data["journals"]}

    for title, clusters, note in TARGETS:
        if title in existing:
            print(f"已存在，跳过：{title}")
            continue
        cands = search(title)
        hit = None
        for c in cands:
            dn = (c.get("display_name") or "").lower()
            # 只接受标题高度吻合、且确实是期刊的对象
            if title.lower()[:14] in dn and c.get("type") == "journal":
                hit = c
                break
        if not hit:
            print(f"仍未找到：{title}")
            continue

        stats = hit.get("summary_stats") or {}
        rec = {
            "title": title,
            "title_openalex": hit.get("display_name"),
            "issn": (hit.get("issn") or [""])[0],
            "issn_l": hit.get("issn_l"),
            "source_id": hit.get("id"),
            "works_count": hit.get("works_count"),
            "cited_by_count": hit.get("cited_by_count"),
            "two_yr_mean_citedness": round(stats.get("2yr_mean_citedness") or 0, 3),
            "h_index": stats.get("h_index"),
            "is_oa": hit.get("is_oa"),
            "clusters": clusters,
        }
        data["journals"].append(rec)
        print(f"已补入：{title} -> {rec['title_openalex']}  2yr={rec['two_yr_mean_citedness']}  works={rec['works_count']}")
        time.sleep(0.2)

    with open("journals.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"\n期刊总数：{len(data['journals'])}")


if __name__ == "__main__":
    main()
