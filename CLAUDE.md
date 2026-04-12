# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Info Aggregator — 从 GitHub Trending、arXiv、RSS、Reddit 多平台聚合最新技术资讯，输出为 JSON 文件，供下游 Agent 生成报告。

## Commands

```bash
# 安装依赖
pip install -r requirements.txt

# 运行（输出到 output/aggregated_YYYYMMDD_HHMMSS.json）
python main.py
```

无测试框架，无 lint 配置。Python 项目使用虚拟环境（venv/）。

## Architecture

**执行流程**: `main.py` 入口 → `load_config()` 加载 YAML → `build_fetchers()` 工厂方法构建 Fetcher 列表 → `Aggregator.run()` 依次调度 → `JsonWriter.write()` 输出 JSON。

**Fetcher 模式**（策略模式）:
- `BaseFetcher`（`fetchers/base.py`）是抽象基类，定义 `fetch()` 和 `source_name` 接口
- 每个平台一个子类：`GithubTrendingFetcher`、`ArxivFetcher`、`RssFetcher`、`RedditFetcher`
- 单个 Fetcher 失败不影响其他 Fetcher 执行（`Aggregator` 中 try/except 隔离）

**数据模型**: `models/article.py` 使用 `@dataclass` 定义各平台数据类（`GithubItem`、`ArxivItem`、`RssItem`、`RedditItem`）。`Aggregator` 通过 `dataclasses.asdict()` 统一转为字典。

**配置**: `config/config.yaml` 管理所有平台参数；`.env` 文件（通过 python-dotenv 加载）存放 Reddit API 凭据（`REDDIT_CLIENT_ID`、`REDDIT_CLIENT_SECRET`），环境变量优先于 YAML 中的值。

**输出**: `writer.py` 将聚合结果包装为 `{"generated_at": ..., "sources": {...}}` 结构写入 JSON 文件。

## Adding a New Platform

1. 在 `fetchers/` 新建 `xxx_fetcher.py`，继承 `BaseFetcher`，实现 `fetch()` 和 `source_name`
2. 在 `models/article.py` 中添加对应的 `@dataclass` 数据类
3. 在 `main.py` 的 `build_fetchers()` 中读取配置并注册新 Fetcher
