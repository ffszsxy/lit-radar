#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期刊白名单校验脚本
==================
作用：把候选期刊的 ISSN 交给 OpenAlex 逐条核验，确认该刊真实存在、
      拿到 OpenAlex 的 source_id（后续抓论文要用它当过滤条件）。

为什么要校验：
  期刊 ISSN 记错一个数字，整条抓取链路就会静默抓到 0 篇，
  且不会报错——这是这类管道最隐蔽的失败模式。所以宁可多跑一步校验。

输出：journals.json（含 source_id、2年平均被引、h指数等原始指标）
"""

import json
import time
import urllib.parse
import urllib.request

MAILTO = "literature-radar@example.com"   # OpenAlex 建议带上邮箱，便于识别流量来源

# ---------------------------------------------------------------- 候选期刊表
# 四个聚类标签：
#   polcomm    政治传播
#   compol     计算政治学
#   compcomm   计算传播学
#   psy        政治心理学
#   gensci     政治学综合（比较政治、国际关系、政治行为等）
JOURNALS = [
    # ---------------- 政治传播 ----------------
    ("Political Communication",                       "1058-4609", ["polcomm"]),
    ("The International Journal of Press/Politics",    "1940-1612", ["polcomm"]),
    ("Journal of Information Technology & Politics",   "1933-1681", ["polcomm", "compol"]),
    ("Political Communication Review",                 "",          ["polcomm"]),   # 无 ISSN 占位，会被自动跳过
    ("Journalism & Mass Communication Quarterly",     "1077-6990", ["polcomm", "compcomm"]),
    ("Mass Communication and Society",                 "1520-5436", ["polcomm"]),
    ("Media, Culture & Society",                       "0163-4437", ["polcomm"]),
    ("European Journal of Communication",              "0267-3231", ["polcomm"]),
    ("Journalism",                                     "1464-8849", ["polcomm"]),
    ("Digital Journalism",                             "2167-0811", ["polcomm", "compcomm"]),
    ("Journalism Studies",                             "1461-670X", ["polcomm"]),
    ("Communication Theory",                           "1050-3293", ["polcomm"]),
    ("Journal of Communication",                       "0021-9916", ["polcomm", "compcomm"]),
    ("Human Communication Research",                   "0360-3989", ["polcomm"]),
    ("Communication Research",                         "0093-6502", ["polcomm", "compcomm"]),
    ("Communication Methods and Measures",             "1931-2458", ["polcomm", "compcomm"]),
    ("Science Communication",                          "1075-5470", ["polcomm"]),
    ("Public Understanding of Science",                "0963-6625", ["polcomm"]),
    ("International Journal of Communication",         "1932-8036", ["polcomm"]),
    ("Public Relations Review",                        "0363-8111", ["polcomm"]),

    # ---------------- 计算政治学 ----------------
    ("Political Analysis",                             "1047-1987", ["compol"]),
    ("Political Science Research and Methods",         "2049-8470", ["compol"]),
    ("Journal of Experimental Political Science",      "2052-2630", ["compol"]),
    ("Research & Politics",                            "2053-1680", ["compol"]),
    ("Journal of Computational Social Science",        "2432-2717", ["compol", "compcomm"]),
    ("Social Science Computer Review",                 "0894-4393", ["compol", "compcomm"]),
    ("Big Data & Society",                             "2053-9517", ["compol", "compcomm"]),
    ("Journal of Social Computing",                    "2689-1258", ["compol", "compcomm"]),
    ("Policy & Internet",                              "1944-2866", ["compol"]),
    ("Government Information Quarterly",               "0740-624X", ["compol"]),

    # ---------------- 计算传播学 ----------------
    ("New Media & Society",                            "1461-4448", ["compcomm", "polcomm"]),
    ("Journal of Computer-Mediated Communication",     "1083-6101", ["compcomm"]),
    ("Information, Communication & Society",           "1369-118X", ["compcomm", "polcomm"]),
    ("Social Media + Society",                         "2056-3051", ["compcomm", "polcomm"]),
    ("The Information Society",                        "0197-2243", ["compcomm"]),
    ("Computational Communication Research",           "2666-0039", ["compcomm"]),   # 开放获取
    ("Internet Research",                              "1066-2243", ["compcomm"]),
    ("Telematics and Informatics",                     "0736-5853", ["compcomm"]),

    # ---------------- 政治心理学 ----------------
    ("Political Psychology",                           "0162-895X", ["psy", "gensci"]),
    ("Journal of Social and Political Psychology",     "2195-3325", ["psy"]),
    ("Political Behavior",                             "0190-9320", ["psy", "gensci"]),
    ("Public Opinion Quarterly",                       "0033-362X", ["psy", "polcomm"]),
    ("International Journal of Public Opinion Research","0954-2892", ["psy", "polcomm"]),
    ("Journal of Elections, Public Opinion and Parties","1745-7289", ["psy", "polcomm"]),
    ("Electoral Studies",                              "0261-3794", ["psy", "gensci"]),
    ("Political Studies",                              "0032-3217", ["gensci", "psy"]),
    ("Political Research Quarterly",                   "1065-9129", ["gensci"]),
    ("Journal of Political Ideologies",                "1356-9317", ["psy"]),

    # ---------------- 政治学综合 ----------------
    ("American Political Science Review",              "0003-0554", ["gensci"]),
    ("American Journal of Political Science",          "0092-5853", ["gensci"]),
    ("The Journal of Politics",                        "0022-3816", ["gensci"]),
    ("Comparative Political Studies",                  "0010-4140", ["gensci"]),
    ("British Journal of Political Science",           "0007-1234", ["gensci"]),
    ("Perspectives on Politics",                       "1537-5927", ["gensci"]),
    ("Comparative Politics",                           "0010-4159", ["gensci"]),
    ("World Politics",                                 "0043-8871", ["gensci"]),
    ("International Organization",                     "0020-8183", ["gensci"]),
    ("International Studies Quarterly",                "0020-8833", ["gensci"]),
    ("European Journal of International Relations",    "1354-0661", ["gensci"]),
    ("Party Politics",                                 "1354-0688", ["gensci"]),
    ("Government and Opposition",                      "0017-257X", ["gensci"]),
    ("West European Politics",                         "0140-2382", ["gensci"]),
    ("Democratization",                                "1351-0347", ["gensci"]),
    ("Political Geography",                            "0962-6298", ["gensci"]),
    ("PS: Political Science & Politics",               "1049-0965", ["gensci"]),
    ("Annual Review of Political Science",             "1094-2939", ["gensci"]),
    ("Journal of Conflict Resolution",                 "0022-0027", ["gensci"]),
    ("Political Studies Review",                       "1478-9299", ["gensci"]),
]


def _get(url, retries=3):
    """带重试的 GET，返回解析后的 JSON。OpenAlex 偶发 5xx 时退避重试。"""
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LiteratureRadar/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))
    return None


def lookup_source(issn):
    """用 ISSN 查 OpenAlex source。查不到返回 None。"""
    url = f"https://api.openalex.org/sources/issn:{issn}?mailto={MAILTO}"
    try:
        d = _get(url)
        if d and d.get("id"):
            return d
    except Exception:
        return None
    return None


def main():
    out = []
    skipped = []
    failed = []

    for idx, (title, issn, clusters) in enumerate(JOURNALS, 1):
        if not issn:
            skipped.append({"title": title, "reason": "缺 ISSN"})
            continue

        d = lookup_source(issn)
        time.sleep(0.12)   # 温和限速，避免触发 OpenAlex 预算/频次限制

        if not d:
            failed.append({"title": title, "issn": issn})
            print(f"[{idx:02d}] 失败  {title}  ({issn})")
            continue

        stats = d.get("summary_stats") or {}
        rec = {
            "title": title,
            "title_openalex": d.get("display_name"),
            "issn": issn,
            "issn_l": d.get("issn_l"),
            "source_id": d.get("id"),
            "works_count": d.get("works_count"),
            "cited_by_count": d.get("cited_by_count"),
            "two_yr_mean_citedness": round(stats.get("2yr_mean_citedness") or 0, 3),
            "h_index": stats.get("h_index"),
            "is_oa": d.get("is_oa"),
            "clusters": clusters,
        }
        out.append(rec)
        # 名称不一致时打出来，方便人工核对是不是 ISSN 串了
        flag = "" if (d.get("display_name") or "").lower().startswith(title.lower()[:12]) else "  <-- 名称需核对"
        print(f"[{idx:02d}] 成功  {title} -> {d.get('display_name')}  2yr={rec['two_yr_mean_citedness']}{flag}")

    print("\n======== 汇总 ========")
    print(f"成功 {len(out)}  失败 {len(failed)}  跳过 {len(skipped)}")
    if failed:
        print("\n失败清单（需修正 ISSN）：")
        for f in failed:
            print(f"  - {f['title']}  ({f['issn']})")

    with open("journals.json", "w", encoding="utf-8") as fp:
        json.dump({"journals": out, "failed": failed, "skipped": skipped},
                  fp, ensure_ascii=False, indent=2)
    print("\n已写出 journals.json")


if __name__ == "__main__":
    main()
