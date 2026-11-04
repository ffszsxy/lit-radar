# 文献雷达 · 政治传播与计算社会科学论文监测

一个每月自动刷新、可部署到公网的文献跟踪站。覆盖 **政治传播、计算政治学、计算传播学、政治心理学、政治学综合** 五个聚类共 63–67 本英文学术期刊，并对开放获取论文生成 **8 部分全文精读**。

---

## 一、打开就能用的那个文件

**`文献雷达.html`** —— 单文件、双击即开，数据已内联，不需要服务器、不需要联网（图表库走 CDN，断网时图表降级但不影响文献流）。

---

## 二、这套系统由四支脚本组成

```
文献雷达/
├── 文献雷达.html          ← 成品页面（build_site.py 生成，不要手改）
├── template.html          ← 页面骨架与样式
├── app.js                 ← 前端交互
├── build_journals.py      ← 期刊白名单校验（ISSN → OpenAlex source_id）
├── fetch_monthly.py       ← 主引擎：抓论文 + 算档位
├── deep_read.py           ← 全文获取与抽取（OA 自动 / 付费墙走 inbox）
├── preview.py             ← 精读辅助：按章节切出关键片段
├── build_site.py          ← 把数据 + 模板合成最终 HTML
├── journals.json          ← 期刊白名单（67 本，含 source_id 与指标）
├── summaries.json         ← 8 部分精读内容（12 篇，按 DOI 索引）
├── quartiles_override.csv.example  ← 官方分区覆盖表的格式示例
├── data/                  ← 抓取结果（papers.json / meta.json）
├── fulltext/              ← 论文全文纯文本（.gitignore 里排除，见第八节）
├── inbox/                 ← 你手动下载的 PDF 放这里
└── _shots/                ← 自检截图，非交付物
```

---

## 三、每月怎么更新

```bash
# 1. 抓最近 35 天的增量（约 2 分钟）
python3 fetch_monthly.py --days 35

# 2. 重建页面
python3 build_site.py

# 3. （可选）把 OA 新论文的全文抓下来，为精读做准备
python3 deep_read.py --auto --limit 15
```

抓取是**幂等**的：同一篇论文按 DOI 去重，重复跑不会产生重复条目，也不会覆盖已精读的内容。

想让我代跑并重新发布，直接说「更新文献雷达」即可。

---

## 四、8 部分精读是怎么来的（这一条请务必读完）

精读的八个部分是：

1. 标题与摘要　2. 引言（背景/动机/目标）　3. 理论综述　4. 研究问题
5. 研究设计　6. 主要发现　7. 结论与讨论　8. 重要参考文献

**第 3、5、7、8 部分只能从全文读出来，摘要里没有。** 所以精读分两条通道：

| 论文类型 | 比例（本期） | 全自动？ |
|---|---|---|
| 开放获取（OA） | 1377 / 2130 ≈ 65% | 是，`deep_read.py --auto` 自动下载并抽正文 |
| 付费墙 | 约 35% | 否，需你登录后手动下载 |

**付费墙论文为什么不做自动抓取**：出版社明文禁止批量下载，图书馆会监测异常流量；一旦触发，被停的往往不是你一个账号，而是南大整个 IP 段。所以这里只提供「点击跳转 → CARSI 登录 → 自己存 PDF」的通道。

**付费墙论文进精读队列的操作**：

1. 在页面点「南大图书馆下载」，校外访问时选 `Institutional login / 机构登录`，用统一身份认证账号登录；
2. 把下载到的 PDF 丢进 `inbox/` 目录；
3. 跑 `python3 deep_read.py --inbox`；
4. 说一句「精读新论文」，我读完全文后写入 `summaries.json` 并重建页面。

---

## 五、分区口径：这一项需要你补一份文件

页面默认显示的 Q1–Q4 是 **候选刊内部相对位次**，不是 JCR 官方分区：

- 在期刊的主学科群内，按 OpenAlex 记录的「近两年平均被引数」排名；
- 前 25% 记为 Q1，25–50% 记为 Q2；
- 每篇卡片左侧的徽标可直接对照，方法说明区也写明了口径。

**为什么不直接用 JCR**：JCR 是付费库，Scimago 的公开数据源明确禁止自动化抓取，任何免费指标的硬算都会失真（例如 Political Research Quarterly 会被压到 Q4）。

**要换成官方口径**，只需两步：

1. 从南大图书馆的 JCR 或 Scopus 导出期刊分区表，整理成两列 CSV：

```csv
issn,quartile
1058-4609,Q1
0162-895X,Q1
0022-3812,Q2
```

2. 存为 `quartiles_override.csv`，重跑 `python3 build_site.py`。

全站立刻切换为官方口径，`meta.json` 里会记录 `quartile_source: official`，区分哪些档位来自官方表、哪些是推算的。

---

## 六、发布到公网

页面已经是纯静态单文件，三种上线方式：

- **豆包网页链接**：`lark-cli apps +deploy --file-path ./文献雷达.html`，返回一个公网可访问链接（本期已执行）；
- **GitHub Pages**：把 HTML 放进仓库，开启 Pages；
- **任意静态托管**：Vercel / Netlify / 对象存储均可，无需后端。

注意：发布出去的是**当前这一期快照**。每月更新后需要重新发布一次，页面才会变。

---

## 七、已知限制

- **无中文标题**。OpenAlex 不提供中文译名，页面标题为英文原文；摘要同理。
- **摘要缺失约 10%**（2130 篇中 219 篇无摘要），卡片会显示"该库未提供摘要"。
- **分区为相对位次**，正式场合请使用官方覆盖表（见第五节）。
- **精读只覆盖已取得全文的论文**。本期 12 篇（全部来自开放获取全文，逐篇读过正文后写成），其余为「精读（需全文）」状态——点这个按钮会打开抽屉说明原因与补齐办法。

---

## 八、放进 GitHub 怎么管

仓库已经在本地初始化好了（`git` 已 init、首笔提交已打完、`.gitignore` 已配），你只需要在 GitHub 建一个空仓库，然后：

```bash
cd 文献雷达
git remote add origin git@github.com:<你的用户名>/<仓库名>.git
git push -u origin main
```

没有 SSH key 就用 HTTPS：`git remote add origin https://github.com/<你的用户名>/<仓库名>.git`，push 时按提示登录。

**什么进仓库、什么不进**（由 `.gitignore` 决定）：

| 内容 | 入库 | 原因 |
|---|---|---|
| 脚本、模板、`journals.json`、`summaries.json`、`data/`、`文献雷达.html` | 是 | 自产内容，可自由分发，总量约 10 MB |
| `fulltext/*.pdf`、`fulltext/*.txt` | 否 | 出版社版权，公开仓库再分发 PDF 属于侵权 |
| `inbox/`、`quartiles_override.csv` | 否 | 含你下载的付费全文与机构订阅数据 |
| `_shots/`、`_backup/` | 否 | 过程产物 |

**每月自动更新**：仓库里带了 `.github/workflows/monthly-fetch.yml`，每月 1 日北京时间 10:17 在 GitHub Actions 上跑 `fetch_monthly.py` + `build_site.py` 并把结果提交回来。脚本只依赖 OpenAlex 的公开 API，不需要任何密钥。

注意：Actions 只更新仓库里的数据与页面，**不会**替你发布到豆包链接——那一步要用本地的 `lark-cli apps +deploy --file-path ./文献雷达.html --app-id app_17hc7cdamre`，需要你本机的登录态。所以本地那条定时任务（每月 1 日 10:17）仍然保留，它负责「抓 + 建 + 发布」的全流程；Actions 是仓库侧的备份与版本管理。

**开 GitHub Pages**：仓库 Settings → Pages → Source 选 `main` 分支根目录，即可得到一个 `https://<用户名>.github.io/<仓库名>/文献雷达.html` 的访问地址，作为豆包链接的备线。

- **"本月新增"按数据内最新月份统计**，不是自然月，避免月初空窗。
