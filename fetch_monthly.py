#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
政治传播 / 计算政治学 / 计算传播学 / 政治心理学 —— 月度文献抓取引擎
====================================================================

数据源：OpenAlex（开放学术数据库，免费、无需 API Key，覆盖 Crossref + 出版社元数据）
口径说明：
  * 分区为"免费口径"，按期刊近两年平均被引数（2yr_mean_citedness）在同学科群内的
    百分位换算：前 25% = Q1，25%~50% = Q2。这不是 JCR 官方分区，
    但每月自动重算，可复现、可追溯，且不依赖任何付费数据库。
  * 全文 PDF 只抓开放获取（OA）的，付费墙论文一律只给 DOI 跳转链接，
    由用户经南大 CARSI 统一认证自行下载 —— 不做批量爬取，避免封 IP / 封号。

用法：
    python3 fetch_monthly.py                # 默认抓最近 400 天
    python3 fetch_monthly.py --days 45      # 只抓最近 45 天（月度增量）
    python3 fetch_monthly.py --oa-only      # 只抓开放获取论文
"""

import argparse
import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
MAILTO = "literature-radar@example.com"

# 聚类中文名，用于前端展示
CLUSTER_LABEL = {
    "polcomm":  "政治传播",
    "compol":   "计算政治学",
    "compcomm": "计算传播学",
    "psy":      "政治心理学",
    "gensci":   "政治学综合",
}


def _get(url, retries=4):
    """带指数退避的 GET。OpenAlex 在共享 IP 上有每日预算，偶发 429 需退让。"""
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LiteratureRadar/1.0"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 403, 503):
                time.sleep(4 * (attempt + 1))
                continue
            raise
        except Exception as e:
            last_err = e
            time.sleep(2 * (attempt + 1))
    print(f"  ! 请求失败，已放弃: {last_err}")
    return None


def rebuild_abstract(inv_idx):
    """OpenAlex 把摘要存成 {词: [位置...]} 的倒排索引，这里还原成正常文本。"""
    if not inv_idx:
        return ""
    positions = []
    for word, idxs in inv_idx.items():
        for i in idxs:
            positions.append((i, word))
    positions.sort()
    text = " ".join(w for _, w in positions)
    # 摘要里常混入 "Abstract" 前缀与多余空白
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_override():
    """
    读取用户提供的官方分区表（JCR / Scopus 导出）。
    有这个文件就以它为准——免费指标算出来的位次只能当参考，不能冒充官方分区。

    CSV 两列即可：issn,quartile
    """
    path = os.path.join(BASE, "quartiles_override.csv")
    if not os.path.exists(path):
        return {}
    import csv
    m = {}
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            issn = (row.get("issn") or "").strip()
            q = (row.get("quartile") or "").strip().upper()
            if issn and q in ("Q1", "Q2", "Q3", "Q4"):
                m[issn] = q
    return m


def assign_quartiles(journals):
    """
    默认口径：在"主学科群"内部，按期刊近两年平均被引数排名换算四档
    （前 25% = Q1，25-50% = Q2，50-75% = Q3，其余 Q4）。

    为什么限定在主学科群内排名，而不跨学科统一排名：
      不同学科的引用文化差异极大（信息科学类刊物篇均被引常年高于政治学类），
      跨学科统一排名会把一本政治学强刊压到 Q4。限定在同一学科群内比较，
      位次才具备解释力。

    为什么这本刊只归一个学科群：
      同一本刊若同时归入多个群，会出现"在小群里排第一、在大群里排末位"的矛盾，
      取最高档又会系统性高估。因此以期刊的第一聚类作为主学科群，只排名一次。

    必须明确：这仍是"候选刊内部相对位次"，不等于 JCR 官方分区。
    若存在 quartiles_override.csv，则以官方分区覆盖本结果。
    """
    from collections import defaultdict

    override = load_override()
    by_primary = defaultdict(list)
    for j in journals:
        primary = j["clusters"][0]
        by_primary[primary].append(j)

    for cluster, items in by_primary.items():
        ranked = sorted(items, key=lambda x: x["two_yr_mean_citedness"], reverse=True)
        n = len(ranked)
        for rank_pos, j in enumerate(ranked, start=1):
            pct = rank_pos / n
            if pct <= 0.25:
                q = "Q1"
            elif pct <= 0.50:
                q = "Q2"
            elif pct <= 0.75:
                q = "Q3"
            else:
                q = "Q4"
            j["quartile_computed"] = q
            j["quartile_note"] = {
                "cluster": cluster,
                "cluster_label": CLUSTER_LABEL.get(cluster, cluster),
                "rank": rank_pos,
                "total": n,
                "percentile": round(pct * 100, 1),
            }
            # 官方分区优先
            j["quartile"] = override.get(j.get("issn_l") or "", override.get(j.get("issn") or "", q))
            j["quartile_source"] = "official" if (j.get("issn_l") in override or j.get("issn") in override) else "computed"
    return journals


def fetch_journal_works(journal, since_date, per_page=40):
    """抓某本期刊在 since_date 之后发表的论文。"""
    sid = journal["source_id"].split("/")[-1]      # 形如 https://openalex.org/S123 -> S123
    params = {
        "filter": f"primary_location.source.id:{sid},from_publication_date:{since_date},type:article",
        "sort": "publication_date:desc",
        "per-page": str(per_page),
        "mailto": MAILTO,
        "select": ("id,doi,title,publication_date,authorships,primary_location,"
                   "cited_by_count,open_access,abstract_inverted_index,type,"
                   "referenced_works,topics,biblio"),
    }
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    d = _get(url)
    if not d:
        return []
    return d.get("results", [])


def normalize(work, journal):
    """把 OpenAlex 的 work 记录压成前端需要的最小结构。"""
    auths = work.get("authorships") or []
    names = []
    for a in auths:
        nm = (a.get("author") or {}).get("display_name")
        if nm:
            names.append(nm)

    oa = work.get("open_access") or {}
    loc = work.get("primary_location") or {}
    topics = [t.get("display_name") for t in (work.get("topics") or [])[:3] if t.get("display_name")]
    biblio = work.get("biblio") or {}

    abstract = rebuild_abstract(work.get("abstract_inverted_index"))
    if len(abstract) > 1200:
        abstract = abstract[:1200].rsplit(" ", 1)[0] + "…"

    doi = (work.get("doi") or "").replace("https://doi.org/", "")
    return {
        "id": work.get("id"),
        "title": (work.get("title") or "").strip(),
        "doi": doi,
        "date": work.get("publication_date") or "",
        "authors": names,
        "journal": journal["title"],
        "journal_display": journal.get("title_openalex") or journal["title"],
        "clusters": journal["clusters"],
        "quartile": journal.get("quartile"),
        "quartile_computed": journal.get("quartile_computed"),
        "quartile_source": journal.get("quartile_source"),
        "cluster_note": journal.get("quartile_note"),
        "cited_by": work.get("cited_by_count") or 0,
        "is_oa": bool(oa.get("is_oa")),
        "oa_url": oa.get("oa_url") or "",
        "landing": (loc.get("landing_page_url") or ""),
        "abstract": abstract,
        "topics": topics,
        "volume": biblio.get("volume"),
        "issue": biblio.get("issue"),
        "first_page": biblio.get("first_page"),
        "ref_count": len(work.get("referenced_works") or []),
        "refs": work.get("referenced_works") or [],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=400, help="抓取最近多少天")
    ap.add_argument("--oa-only", action="store_true", help="只保留开放获取论文")
    ap.add_argument("--per-journal", type=int, default=40, help="每刊最多抓几篇")
    args = ap.parse_args()

    os.makedirs(DATA_DIR, exist_ok=True)

    with open(os.path.join(BASE, "journals.json"), encoding="utf-8") as f:
        jdata = json.load(f)
    journals = jdata["journals"]
    journals = assign_quartiles(journals)

    since = (datetime.now(timezone.utc) - timedelta(days=args.days)).strftime("%Y-%m-%d")
    print(f"抓取起点 {since}，期刊 {len(journals)} 本\n")

    all_papers = []
    per_journal_stat = []
    for i, j in enumerate(journals, 1):
        works = fetch_journal_works(j, since, args.per_journal)
        papers = [normalize(w, j) for w in works if (w.get("title") or "").strip()]
        if args.oa_only:
            papers = [p for p in papers if p["is_oa"]]
        all_papers.extend(papers)
        per_journal_stat.append({
            "title": j["title"],
            "quartile": j["quartile"],
            "count": len(papers),
            "clusters": j["clusters"],
        })
        print(f"[{i:02d}/{len(journals)}] {j['quartile']}  {len(papers):>2} 篇  {j['title']}")
        time.sleep(0.1)

    # 按 DOI 去重（Crossref 偶有重复登记）
    seen, uniq = set(), []
    for p in all_papers:
        key = p["doi"].lower() or p["id"]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(p)

    uniq.sort(key=lambda x: x["date"], reverse=True)

    meta = {
        "generated_at": datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M"),
        "since": since,
        "total": len(uniq),
        "oa_count": sum(1 for p in uniq if p["is_oa"]),
        "journal_count": len(journals),
        "quartile_method": ("默认口径：按期刊近两年平均被引数（2yr_mean_citedness）"
                            "在其主学科群内部排名换算档位（前25%=Q1），为候选刊内部相对位次，"
                            "不是 JCR 官方分区。放入 quartiles_override.csv 可用官方分区覆盖。"),
        "source": "OpenAlex (openalex.org)",
        "per_journal": per_journal_stat,
        "journals": [{k: j[k] for k in ("title", "quartile", "clusters", "two_yr_mean_citedness",
                                       "issn", "works_count", "source_id")} for j in journals],
    }

    with open(os.path.join(DATA_DIR, "papers.json"), "w", encoding="utf-8") as f:
        json.dump(uniq, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(DATA_DIR, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"\n合计 {len(uniq)} 篇（其中开放获取 {meta['oa_count']} 篇）")
    print(f"已写出 data/papers.json 与 data/meta.json")


if __name__ == "__main__":
    main()
