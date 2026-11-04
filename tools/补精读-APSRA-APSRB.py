# -*- coding: utf-8 -*-
"""补入 5 篇新精读：APSR×2、Perspectives on Politics×3。内容来自实际读全文。"""

NEW = {}

NEW["10.1017/s0003055426101865"] = {
    "read_at": "2026-11-04",
    "depth": "全文精读",
    "sections": [
        {"no": "01", "title": "标题与摘要", "text":
         "研究对象：巴西全国性商业团体「竞争巴西运动」（MBC，51 家企业）在 2019 年养老金改革众议院表决前对议员的游说，以及议员为何会对游说信息作出反应。\n\n主要发现：议员对游说信息中的「信息线索」敏感——当信息强调了该团体的成员规模、经济分量与行业覆盖面时，议员更可能投赞成票；平均效应在 4–5 个百分点。作者据此提出「基于线索的说服」机制：议员不是在权衡政策本身，而是在判断「支持这个立场是否政治上安全、是否可信」。"},
        {"no": "02", "title": "引言", "text":
         "背景：利益集团对政策的影响是代议制民主的核心议题，但因果识别极难——竞选献金、行政压力、意识形态接近等混杂因素难以剥离。数字民主时代游说转向 WhatsApp 等私人通道，更难追踪。\n\n动机：既有研究多问「游说有没有用」，很少问「议员在什么条件下会听」。作者把分析单位从集团移到议员身上。\n\n目标：用现场实验隔离出「信息内容」这一单一变量（发送者固定不变），再以游说者调查实验与精英访谈三角互证。"},
        {"no": "03", "title": "理论综述", "text":
         "作者对话三条文献：\n\n一、信息型游说（informational lobbying）——集团的核心资源不是钱而是信息，议员依赖集团提供的政策后果评估来降低决策成本。\n\n二、精英信号与启发式（cue-based persuasion）——议员时间稀缺，用低成本线索判断立场的安全性；Kalla & Broockman (2016) 的议员游说实验提供了直接基准。\n\n三、集团「广度」的政治学——成员规模、跨行业联盟常被视为结构性权力，作者反转这一视角：广度不是既有的结构优势，而是集团主动通过措辞「建构」并展示出来的东西。"},
        {"no": "04", "title": "研究问题", "text":
         "总问题：议员是否会对游说信息中的组织特征线索作出反应？\n\n拆成三问：\n① 强调成员规模、经济重要性、行业覆盖的同一封游说信息，是否提高议员的赞成票概率？\n② 游说者自己是否相信这类线索有效（即该机制在从业者认知中是否成立）？\n③ 资深政治行动者如何解释这一机制，能否补充实验无法呈现的过程细节？"},
        {"no": "05", "title": "研究设计", "text":
         "现场实验（主证据）：目标总体为众议院全部 513 名议员（4 人实验中离任），阻断随机化（block randomization，按三组政治条件分块），块内以 50% 概率分配处理。表决前三天，两名议员将密封信封亲手交到每位议员的幕僚长手中；同日同一批信息通过 WhatsApp 发到议员私人手机。处理版强调 MBC 的成员数量、经济权重与行业跨度，控制版保留同样的支持改革论点但删去集团身份信息。因变量为记名投票（roll-call）中的赞成票，主估计量为 ITT。\n\n调查实验（机制）：对游说者用与现场实验完全相同的文案，10 点量表测「议员会读并重视的概率」「会据此投票的概率」。\n\n访谈：前总统、部长、多名众议员的深度访谈。"},
        {"no": "06", "title": "主要发现", "text":
         "① 主实验 ITT 为正，处理组更可能投赞成票，平均效应 4–5 个百分点；在基线支持率已很高的情境下，这一幅度具有实质意义；由于是 ITT，对真正阅读了材料的议员而言效应更大。稳健性检验中，处理组也更反对阻挠议事（filibuster）的动议。\n\n② 游说者调查：处理信息使「议员会读」的预期提高 3.4 分（0.68 个标准差，p<0.001），「议员会据此投票」的预期提高 2.8 分（0.57 个标准差，p<0.001）——说明从业者的直觉与实验结果同向。\n\n③ 访谈补充了过程：议员助理会把「谁在推、代表多少人」当作筛选信号，决定这封信是否值得送到议员桌上。"},
        {"no": "07", "title": "结论与讨论", "text":
         "结论：利益集团的影响力可以部分还原为「如何描述自己」——把成员规模与经济分量写进信息，就改变了议员的投票计算。这把「结构性权力」与「说服」两条脉络接了起来。\n\n方法论贡献：在一个「高基线支持率」的议题上做立法者层面的现场实验，证明即使在效应空间被压缩的情境下，信息线索依然可辨识。\n\n局限与延伸：单一国家、单一议题（养老金改革）、样本为精英因而统计功效有限；效应是否随议题显著性与议员选举压力变化，尚待检验。对中国的可比问题是：行业协会与商会的信息报送，是否也通过「代表性广度」获得政策回应。"},
        {"no": "08", "title": "重要参考文献", "list": [
            "Kalla, J. L., & Broockman, D. E. (2016). Campaign Contributions Facilitate Access to Congressional Officials: A Randomized Field Experiment. American Journal of Political Science, 60(3), 545–558.",
            "Baumgartner, F. R., et al. (2009). Lobbying and Policy Change: Who Wins, Who Loses, and Why. University of Chicago Press.",
            "Gilens, M., & Page, B. I. (2014). Testing Theories of American Politics: Elites, Interest Groups, and Average Citizens. Perspectives on Politics, 12(3), 564–581.",
            "Bombardini, M., & Trebbi, F. (2020). Empirical Models of Lobbying. Annual Review of Economics, 12, 391–413.",
            "Rasmussen, A., & Reher, S. (2023). (Re)Defining the Bicameral Game: Lobbying in the EU. Interest Groups & Advocacy.",
            "Butler, D. M., & Miller, D. R. (2022). Does Lobbying Affect Bill Advancement? Evidence from Three State Legislatures. Political Research Quarterly.",
        ]},
    ],
}

NEW["10.1017/s000305542610207x"] = {
    "read_at": "2026-11-04",
    "depth": "全文精读",
    "sections": [
        {"no": "01", "title": "标题与摘要", "text":
         "研究对象：美国选民在「再分配」议题上的真实投票行为（revealed preferences），而非问卷里报告的偏好。\n\n主要发现：选区（precinct）的收入构成与其对再分配公投的支持率系统相关——中低收入选区显著比高收入选区更支持再分配；当选区中「将被加税的高收入家庭」比例上升时，支持率明显下降；最明显的阶级差异出现在共和党占优的选区。"},
        {"no": "02", "title": "引言", "text":
         "背景：美国经济不平等已持续扩大约五十年，再分配政治成为显学；「低收入者更支持再分配」几乎是教科书结论。\n\n问题意识：这一整套知识几乎全部建立在问卷「报告偏好」上——人们在受访的那几分钟里对抽象陈述打分，而不是在投票间里为一项真实加税方案按键。报告偏好与揭示偏好可能并不一致（Wardman 1988 的经典区分）。\n\n目标：用历次再分配公投的真实计票结果，检验经济自利命题是否在行为层面同样成立，并考察党派情境的调节作用。"},
        {"no": "03", "title": "理论综述", "text":
         "两条脉络：\n\n一、经济自利与理性选民——选民能计算物质利益并据此形成政策偏好（Chong 2023；Alesina & La Ferrara 2005；Fong 2001）。\n\n二、自利的「情境条件性」——Gelman (2008) 发现贫富投票差异只在贫困且保守的州显著；Gilens & Thal (2018) 指出富人中利他关切会削弱自利；Pew 的反复调查显示民主党高收入者反而更支持对富人加税，共和党则相反（Cerda 2025；Fingerhut 2017）；Boudreau & MacKenzie (2018) 发现关于不平等加剧的信息只提高了加州共和党人对 Prop 30 的支持。\n\n由此推出核心调节假设：选区党派倾向会削弱甚至反转收入构成与再分配支持的关系。"},
        {"no": "04", "title": "研究问题", "text":
         "① 在真实投票中，选区的收入构成是否与再分配支持率相关？方向是否与「经济自利」一致？\n② 当选区中将被加税的高收入家庭比例上升时，支持率是否下降？\n③ 这种关系是否随选区的党派倾向（民主党总统得票率）而变化？"},
        {"no": "05", "title": "研究设计", "text":
         "数据：21 世纪以来所有可公开获得选区级计票结果的州级再分配公投——6 个州共 8 项公投，合计 73,053 个选区观测。\n\n测量：因变量为各选区对该项公投的赞成率；核心自变量为选区中「收入低于中位数家庭」的比例，以及「高收入家庭（适用拟议加税档）」的占比。\n\n模型：OLS，异方差稳健标准误，按投票年龄人口加权；加入人口学控制；「堆叠」模型纳入公投固定效应（并对交互项做组内去均值处理，避免 Giesselmann & Schmidt-Catran 指出的偏误）；另按党派得票率做交互，并分公投单独估计边际效应。"},
        {"no": "06", "title": "主要发现", "text":
         "① 收入构成与再分配支持存在稳定关系：中低收入选区均显著高于高收入选区。\n② 但当「将被加税的高收入家庭」在选区中占比上升时，支持率显著下滑——自利以「谁会被加税」的具体形式起作用。\n③ 党派调节成立：选区越偏民主党，低收入占比对支持率的正效应越弱，在 4 个案例（AZ、CO 和 2012/2016 的 CA）中甚至反转为负——即高收入的民主党选区反而更支持再分配；把全部案例堆叠后，结论是「低收入选民的自利在共和党选民中最明显」。\n④ 一个自我提醒：收入阶梯上的支持率并非单调递增，中间档位的模式需要谨慎解读。"},
        {"no": "07", "title": "结论与讨论", "text":
         "结论：这是迄今覆盖最广的美国再分配「揭示偏好」研究，用真实计票复现了数十年问卷研究的主要结论，同时给出了问卷难以捕捉的结构——自利是有条件的，它被党派情境放大或抵消。\n\n方法与数据贡献：把「公投计票的选区级结果 + 人口收入分布」这一组合标准化，为后续研究提供了可复制的模板。\n\n局限：选区层级数据存在生态谬误风险（Tam Cho & Gaines 2004），个体层面的机制无法直接识别；只覆盖有公投制度的州，制度选择本身可能带来偏样本。\n\n延伸：可用于检验中国情境下的再分配偏好——如个税起征点、房产税试点的舆情与地方收入结构的关系。"},
        {"no": "08", "title": "重要参考文献", "list": [
            "Gelman, A. (2008). Red State, Blue State, Rich State, Poor State. Princeton University Press.",
            "Gilens, M., & Thal, A. (2018). Doing Well and Doing Good: Affluent Americans' Preferences on Economic Policy. Perspectives on Politics.",
            "Alesina, A., & La Ferrara, E. (2005). Preferences for Redistribution in the Land of Opportunities. Journal of Public Economics, 89(5–6), 897–931.",
            "Boudreau, C., & MacKenzie, S. A. (2018). Wanting What Is Fair: How Party Cues and Information about Income Inequality Affect Public Support for Taxes. Journal of Politics.",
            "Tolbert, C. J., Witko, C., & Wolbers, C. (2019). Public Support for Higher Taxes on the Wealthy: California's Proposition 30. Politics and Governance, 7(2), 351–365.",
            "Piston, S. (2018). Class Attitudes in America. Cambridge University Press.",
        ]},
    ],
}

if __name__ == "__main__":
    import json
    p = "summaries.json"
    d = json.load(open(p, encoding="utf-8"))
    d.update(NEW)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("精读总数：", len(d))
