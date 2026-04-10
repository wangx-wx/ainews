# Info Aggregator

从 GitHub Trending、arXiv、RSS、Reddit 聚合最新资讯，输出为 JSON，供 Agent 生成报告。

## 目录结构

```
info-aggregator/
├── config/
│   └── config.yaml          # 所有配置
├── fetchers/
│   ├── base.py              # 抽象基类
│   ├── github_fetcher.py
│   ├── arxiv_fetcher.py
│   ├── rss_fetcher.py
│   └── reddit_fetcher.py
├── models/
│   └── article.py           # 统一数据模型
├── aggregator.py            # 调度器
├── writer.py                # JSON 输出
├── main.py                  # 入口
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

编辑 `config/config.yaml`：

- **Reddit**：填入 `client_id` 和 `client_secret`
  - 前往 https://www.reddit.com/prefs/apps
  - 创建 "script" 类型应用
  - 复制 client_id（应用名下方的短字符串）和 client_secret

- **RSS**：按需增删 feeds 列表

### 3. 运行

```bash
python main.py
```

输出文件位于 `output/aggregated_YYYYMMDD_HHMMSS.json`

## 输出 JSON 结构

```json
{
  "generated_at": "2026-04-10T10:00:00",
  "sources": {
    "github_trending": [...],
    "arxiv": [...],
    "rss": [...],
    "reddit": [...]
  }
}
```

## 扩展新平台

1. 在 `fetchers/` 下新建 `xxx_fetcher.py`，继承 `BaseFetcher`
2. 在 `models/article.py` 中添加对应数据类
3. 在 `main.py` 的 `build_fetchers()` 中注册即可
