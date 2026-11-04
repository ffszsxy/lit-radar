#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
站点构建器
==========
把 data/papers.json + data/meta.json + summaries.json 注入 template.html，
产出单文件、双击即开的 文献雷达.html。

为什么要有这一步而不是手改 HTML：
  月度更新时数据会变。让 HTML 成为"数据 + 模板"的生成结果，
  每次更新只跑脚本，不碰版面，页面就不会随更新而逐月走样。

用法：
    python3 build_site.py
"""

import json
import os
import re
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(BASE, "template.html")
APP_JS = os.path.join(BASE, "app.js")
OUT = os.path.join(BASE, "文献雷达.html")

CLUSTER_LABEL = {
    "polcomm": "政治传播",
    "compol": "计算政治学",
    "compcomm": "计算传播学",
    "psy": "政治心理学",
    "gensci": "政治学综合",
}

# 期刊封面页、勘误、编委会名单这类记录不是研究论文，会把文献流搞脏
NOISE = re.compile(
    r"(cover and (back|front) matter|front matter|back matter|editorial board|"
    r"table of contents|call for papers|erratum|correction to|retraction|"
    r"list of reviewers|in this issue|issue information|masthead)",
    re.IGNORECASE,
)


def main():
    papers = json.load(open(os.path.join(BASE, "data/papers.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(BASE, "data/meta.json"), encoding="utf-8"))
    summaries = json.load(open(os.path.join(BASE, "summaries.json"), encoding="utf-8"))

    # ---------- 清洗 ----------
    clean = []
    for p in papers:
        if not p.get("title") or len(p["title"]) < 8:
            continue
        if NOISE.search(p["title"]):
            continue
        clean.append(p)
    dropped = len(papers) - len(clean)
    print(f"剔除封面/勘误等非论文记录 {dropped} 条，保留 {len(clean)} 条")

    # ---------- 压缩体积 ----------
    # 摘要截到 520 字符：够判断是否值得读，又不至于让 HTML 膨胀到几 MB
    slim = []
    for p in clean:
        ab = re.sub(r"^\s*abstracts?\b\s*[:.\-—]*\s*", "", p["abstract"] or "", flags=re.I)
        slim.append({
            "id": p["id"].split("/")[-1],
            "t": p["title"],
            "d": p["date"],
            "au": p["authors"][:4],
            "an": len(p["authors"]),
            "j": p["journal"],
            "q": p["quartile"],
            "qc": p.get("quartile_computed"),
            "c": p["clusters"][0],
            "cv": p["cited_by"],
            "oa": p["is_oa"],
            "oau": p.get("oa_url") or "",
            "doi": p["doi"],
            "ab": ab[:2000],
            "abn": len(ab),
            "tp": p["topics"][:3],
            "rc": p["ref_count"],
        })

    # ---------- 趋势：按月 × 聚类 ----------
    month_cluster = defaultdict(Counter)
    for p in slim:
        m = p["d"][:7]
        month_cluster[m][p["c"]] += 1
    months = sorted(month_cluster.keys())
    clusters_order = ["polcomm", "compol", "compcomm", "psy", "gensci"]
    trend = {
        "months": months,
        "labels": [CLUSTER_LABEL[c] for c in clusters_order],
        "keys": clusters_order,
        "series": [
            {"name": CLUSTER_LABEL[c], "key": c,
             "data": [month_cluster[m].get(c, 0) for m in months]}
            for c in clusters_order
        ],
    }

    # ---------- 读数 ----------
    q12 = sum(1 for p in slim if p["q"] in ("Q1", "Q2"))
    oa = sum(1 for p in slim if p["oa"])
    jn = len({p["j"] for p in slim})
    dates = sorted(p["d"] for p in slim)

    data = {
        "meta": {
            "generated_at": meta["generated_at"],
            "since": meta.get("since"),
            "first": dates[0] if dates else "",
            "last": dates[-1] if dates else "",
            "total": len(slim),
            "q12": q12,
            "oa": oa,
            "journals": jn,
            "quartile_method": meta.get("quartile_method"),
            "source": meta.get("source"),
        },
        "labels": CLUSTER_LABEL,
        "papers": slim,
        "summaries": summaries,
        "trend": trend,
    }

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # 防止数据里出现 </script> 提前闭合脚本块
    payload = payload.replace("</", "<\\/")

    html = open(TEMPLATE, encoding="utf-8").read()
    js = open(APP_JS, encoding="utf-8").read()

    html = html.replace("__DATA__", payload)
    html = html.replace("/* __SCRIPT__ */", js)

    # 方法说明里的分区口径文字
    method_q = (
        "本站默认的分区是<b>候选刊内部相对位次</b>：在期刊的主学科群内，按 OpenAlex "
        "记录的近两年平均被引数排名换算档位（前 25% 为 Q1，25–50% 为 Q2）。"
        "它<b>不等于 JCR 官方分区</b>，且同一本刊在不同学科类别下可能落在不同档位。"
        "若你要用于评奖、评优、开题等正式场合，请在项目目录放入 "
        "<b>quartiles_override.csv</b>（两列：issn、quartile），重跑一次构建脚本，"
        "全站即切换为官方口径，页面上会标注数据来源。"
    )
    html = html.replace('<p id="method-q"></p>', f'<p id="method-q">{method_q}</p>')

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)

    # 同步一份 index.html：GitHub Pages 的根路径只认 index.html，
    # 这样 https://<用户名>.github.io/lit-radar/ 就能直接打开，不用拼中文文件名
    import shutil
    shutil.copyfile(OUT, os.path.join(os.path.dirname(OUT) or ".", "index.html"))

    size = os.path.getsize(OUT) / 1024 / 1024
    print(f"已生成 {OUT}　({size:.2f} MB)")
    print(f"论文 {len(slim)} 篇 | Q1+Q2 {q12} 篇 | 开放获取 {oa} 篇 | 期刊 {jn} 本")
    print(f"精读 {len(summaries)} 篇 | 月份跨度 {months[0]} → {months[-1]}")


if __name__ == "__main__":
    main()
