---
name: generate-report
description: |
  运行 Info Aggregator 抓取多平台技术资讯（GitHub Trending、arXiv、RSS、Hacker News），
  并根据模板生成结构化的科技资讯周报（Markdown 格式）。
  当用户要求"生成报告"、"汇总资讯"、"生成周报"、"运行聚合"、"出报告"、
  "抓取最新资讯并汇总"、"generate report"、"run aggregator" 时应触发此 skill。
  即使用户只是说"跑一下"或"来一份周报"，只要上下文与本项目相关，也应使用此 skill。
---

# Generate Report Skill

运行数据抓取 → 读取聚合结果 → 按模板生成周报。

## 项目路径

{project-dir}: `E:/ai-coding/info-aggregator`
模板文件: 本 skill 目录下的 `assets/Template.md`

## 执行步骤

### 第一步：运行数据抓取

```bash
cd {project-dir} && source venv/Scripts/activate && python main.py
```

运行完成后，脚本会输出 JSON 文件路径，格式为 `output/aggregated_YYYYMMDD_HHMMSS.json`。
记下这个路径。

如果运行失败，检查：
- 虚拟环境是否存在（`venv/`）
- 依赖是否安装（`pip install -r requirements.txt`）
- 网络连接是否正常

### 第二步：读取数据

1. 读取上一步生成的 JSON 文件（`{project-dir}/output/aggregated_YYYYMMDD_HHMMSS.json`，取最新的一个）
2. 读取模板文件：本 skill 目录下的 `assets/Template.md`

JSON 数据结构如下：

```
{
  "generated_at": "ISO 时间戳",
  "sources": {
    "hacker_news": [
      {"title", "url", "author", "score", "comments", "published"}
    ],
    "github_trending": [
      {"title", "url", "description", "language", "stars", "today_stars"}
    ],
    "arxiv": [
      {"title", "url", "summary", "authors", "published", "category"}
    ],
    "rss": [
      {"source_name", "title", "url", "summary", "published"}
    ]
  }
}
```

注意：某个 source 的列表可能为空（抓取失败时不影响其他源），此时在报告中注明"本期该源暂无数据"即可。

### 第三步：生成周报

严格按照 `assets/Template.md` 模板的格式生成 Markdown 周报。你必须在第三步开始时先读取模板文件，然后逐板块对照模板结构填充内容。

**数据完整性要求（最重要）**：

- JSON 中每个数据源的**所有条目都必须出现在报告中**，一条都不能遗漏。生成报告前先统计 JSON 中每个 sources 的数组长度，生成后再核对报告中的条目数，确保一致。
- 模板中的示例只展示了 2 条，那只是格式示范，实际条目数由 JSON 数据决定。

**格式规则（必须遵守）**：

- 板块标题（`###`）中的项目名/文章名使用**纯文本**，不要嵌入 Markdown 链接。链接统一放在 `原文地址:` 或 `GitHub 地址:` 独立行中。
- 每个板块的条目之间必须保留与模板一致的行距和分隔线 `---`。
- 任何模板中出现的字段行都不能省略；如果数据源没有对应数据（如 Hacker News 无 `版块`），用 "N/A" 或删除该行但要保持其他字段对齐。
- 模板中的 `> 引用块` 说明行（如 `> 本节来源：...`）需要保留。

**填充策略**：

- **本期摘要**：浏览所有数据源，用 2-3 句话概括最值得关注的内容。要具体，点出项目名、技术方向或关键数据，避免空泛。
- **GitHub Trending**：按 `today_stars` 降序排列每个项目，填写：
  - 项目名称（纯文本）和 `GitHub 地址:` 行放链接
  - 语言、Star 数据直接从字段取
  - "亮点"需要你基于 `description` 用一句话分析为什么值得关注
- **arXiv 论文**：按 `published` 降序排列，填写：
  - 作者取前 3 位 + "等"
  - "核心内容"：从 `summary` 中提炼 1-2 句话说明研究内容和方法
  - "意义"：分析论文的实际影响和应用价值
- **RSS 精选**：按 `source_name` 分组，同一来源内按 `published` 降序：
  - 标题格式：`### {source_name} · {纯文本标题}`
  - 单独一行 `原文地址: {url}`
  - 一段话总结核心观点，100 字以内，保持客观
- **Hacker News**：按 `score` 降序排列：
  - 标题使用**纯文本**（不要加链接），另起一行写 `原文地址: {url}`
  - `**版块**` 字段：Hacker News 无 subreddit 概念，该行省略不写
  - "讨论要点"需要你基于标题推断讨论方向，给出合理的社区观点概括
- **编辑点评**：选择本期最值得关注的一个趋势或事件，给出你的分析和建议

**写作要求**：
- 语言风格：专业但不生硬，面向技术开发者
- 数据准确：所有数字、链接、项目名必须与 JSON 数据一致，不要编造
- 排版整洁：遵循模板的 Markdown 格式，注意分隔线 `---` 的使用
- 如果某个数据源为空数组，在对应板块写"本期该源暂无数据"

### 第四步：输出报告

将生成的周报保存到 `{project-dir}/output/report_YYYYMMDD.md`，其中日期取 `generated_at` 字段中的日期部分。

同时，在终端输出报告的完整路径。

### 第五步：数据完整性校验

生成报告后，执行以下检查：

1. 统计 JSON 中每个 `sources` 键的数组长度（如 `hacker_news` 有 10 条、`github_trending` 有 8 条等）
2. 统计报告中对应板块的实际条目数（数 `###` 标题的数量）
3. 如果两者不一致，说明有数据遗漏，必须回到第三步补全

在终端输出校验结果，格式如：
```
数据校验: hacker_news 10/10 ✓ | github_trending 8/8 ✓ | arxiv 8/8 ✓ | rss 15/15 ✓
```

## 日期和期号

- 日期从 JSON 的 `generated_at` 字段提取
- 期号 = 该年的第几周（ISO week number）
- 报告末尾的数据抓取时间**必须**转换为上海时区（UTC+8），格式严格为 `YYYY-MM-DD HH:MM (UTC+8)`。例如 `generated_at` 为 `2026-04-12T08:48:01+00:00` 时，应输出 `2026-04-12 16:48 (UTC+8)`

## 边界情况

- 如果某个数据源为空，不要省略该板块，保留板块标题并注明"本期该源暂无数据"
- 如果 JSON 中某个字段缺失（如 `description` 为空），用合理的默认值填充（如"暂无描述"）
- 不要修改模板的整体结构，只填充占位符内容
