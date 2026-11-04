#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精读预览器：把一篇论文的全文，按学术论文的标准结构切成关键片段
================================================================
全文动辄 8-12 万字符，整篇读进上下文既不经济也没必要。
真正需要的是：摘要与开头、理论综述、研究问题、研究设计、发现、结论、参考文献。
这个脚本负责定位这些段落边界，并把每段压到指定长度。

用法：python3 preview.py <fulltext 文件名关键词>
"""

import os
import re
import sys

FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fulltext")

# 章节标题的常见写法。学术论文的标题变体很多，这里尽量覆盖。
SECTION_PATTERNS = {
    "lit": [r"\n\s*(?:\d+[\.\s]*)?(?:Literature Review|Theoretical (?:Framework|Background)|"
            r"Theory(?:\s+and\s+[A-Z][a-z]+)?|Background|Prior Research|Previous Research)\b"],
    "rq": [r"\n\s*(?:\d+[\.\s]*)?(?:Research Questions?|Hypotheses?|Expectations?|"
           r"The(?:oretical)? Expectations|Our (?:Argument|Theory))\b"],
    "design": [r"\n\s*(?:\d+[\.\s]*)?(?:Data and Methods?|Methods?|Research Design|Data|"
               r"Empirical Strategy|Analys(?:is|es)|Measurement|Sample)\b"],
    "findings": [r"\n\s*(?:\d+[\.\s]*)?(?:Results?|Findings|Empirical Results|Main Results|"
                 r"Results? and Discussion)\b"],
    "conclusion": [r"\n\s*(?:\d+[\.\s]*)?(?:Conclusion|Discussion|Concluding Remarks|Conclusions?)\b"],
    "refs": [r"\n\s*(?:References|Bibliography|Works Cited)\b"],
}


def find_section(text, keys):
    """返回第一个命中的章节起始位置，找不到返回 -1。"""
    for pat in keys:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.start()
    return -1


def main():
    kw = sys.argv[1] if len(sys.argv) > 1 else ""
    cands = [f for f in os.listdir(FT)
             if f.endswith(".txt") and kw.lower() in f.lower() and not f.startswith("index")]
    if not cands:
        print("没匹配到文件。可选：")
        for f in os.listdir(FT):
            if f.endswith(".txt"):
                print("  ", f)
        return
    path = os.path.join(FT, cands[0])
    text = open(path, encoding="utf-8").read()

    print("=" * 78)
    print("文件：", cands[0], f"（共 {len(text)} 字符）")
    print("=" * 78)

    # 1. 开头：标题 + 摘要 + 引言前半段
    print("\n\n########## [A] 标题 / 摘要 / 引言开头 ##########\n")
    print(text[:5200])

    # 2. 理论综述
    pos = find_section(text, SECTION_PATTERNS["lit"])
    if pos > 0:
        print("\n\n########## [B] 理论综述 ##########\n")
        print(text[pos:pos + 4200])

    # 3. 研究问题 / 假设
    pos = find_section(text, SECTION_PATTERNS["rq"])
    if pos > 0:
        print("\n\n########## [C] 研究问题 / 假设 ##########\n")
        print(text[pos:pos + 3200])

    # 4. 研究设计
    pos = find_section(text, SECTION_PATTERNS["design"])
    if pos > 0:
        print("\n\n########## [D] 研究设计 / 数据与方法 ##########\n")
        print(text[pos:pos + 4200])

    # 5. 发现
    pos = find_section(text, SECTION_PATTERNS["findings"])
    if pos > 0:
        print("\n\n########## [E] 结果 / 发现 ##########\n")
        print(text[pos:pos + 4200])

    # 6. 结论
    pos = find_section(text, SECTION_PATTERNS["conclusion"])
    if pos > 0:
        print("\n\n########## [F] 结论与讨论 ##########\n")
        print(text[pos:pos + 3800])

    # 7. 参考文献开头（只需看前若干条，判断理论谱系）
    pos = find_section(text, SECTION_PATTERNS["refs"])
    if pos > 0:
        print("\n\n########## [G] 参考文献（前段） ##########\n")
        print(text[pos:pos + 3000])


if __name__ == "__main__":
    main()
