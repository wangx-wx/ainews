"""
main.py
程序入口：读取配置 → 构建 Fetcher → 聚合 → 写出 JSON。
"""

import logging
import os
import sys

import yaml
from dotenv import load_dotenv

from aggregator import Aggregator
from fetchers.arxiv_fetcher import ArxivFetcher
from fetchers.github_fetcher import GithubTrendingFetcher
from fetchers.reddit_fetcher import RedditFetcher
from fetchers.rss_fetcher import RssFetcher
from writer import JsonWriter

# ------------------------------------------------------------------ #
#  日志配置
# ------------------------------------------------------------------ #

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ------------------------------------------------------------------ #
#  配置加载
# ------------------------------------------------------------------ #

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config", "config.yaml")


# 在加载配置之前先加载 .env 文件中的环境变量
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ------------------------------------------------------------------ #
#  Fetcher 工厂
# ------------------------------------------------------------------ #

def build_fetchers(cfg: dict) -> list:
    fetchers = []

    # GitHub Trending
    gh = cfg.get("github_trending", {})
    fetchers.append(
        GithubTrendingFetcher(
            language=gh.get("language", ""),
            since=gh.get("since", "daily"),
            limit=gh.get("limit", 10),
        )
    )

    # arXiv
    ax = cfg.get("arxiv", {})
    fetchers.append(
        ArxivFetcher(
            categories=ax.get("categories", ["cs.AI"]),
            max_results=ax.get("max_results", 10),
            sort_by=ax.get("sort_by", "submittedDate"),
        )
    )

    # RSS
    rss = cfg.get("rss", {})
    fetchers.append(
        RssFetcher(
            feeds=rss.get("feeds", []),
            limit_per_feed=rss.get("limit_per_feed", 5),
        )
    )

    # Reddit（优先从环境变量读取凭据，其次使用 config.yaml 中的值）
    rd = cfg.get("reddit", {})
    rd_client_id = os.environ.get("REDDIT_CLIENT_ID", rd.get("client_id", "YOUR_CLIENT_ID"))
    rd_client_secret = os.environ.get("REDDIT_CLIENT_SECRET", rd.get("client_secret", "YOUR_CLIENT_SECRET"))
    if _reddit_configured(rd_client_id, rd_client_secret):
        fetchers.append(
            RedditFetcher(
                client_id=rd_client_id,
                client_secret=rd_client_secret,
                user_agent=rd.get("user_agent", "info-aggregator/1.0"),
                subreddits=rd.get("subreddits", []),
                sort=rd.get("sort", "hot"),
                limit_per_sub=rd.get("limit_per_sub", 5),
            )
        )
    else:
        logger.warning(
            "[Reddit] 未配置 client_id / client_secret，已跳过。"
            "请前往 https://www.reddit.com/prefs/apps 创建应用后填入 config.yaml。"
        )

    return fetchers


def _reddit_configured(client_id: str, client_secret: str) -> bool:
    return (
        client_id != "YOUR_CLIENT_ID"
        and client_secret != "YOUR_CLIENT_SECRET"
        and client_id != "your_client_id"
        and client_secret != "your_client_secret"
    )


# ------------------------------------------------------------------ #
#  主流程
# ------------------------------------------------------------------ #

def main():
    logger.info("=== Info Aggregator 启动 ===")

    try:
        cfg = load_config()
    except FileNotFoundError:
        logger.error(f"配置文件未找到: {CONFIG_PATH}")
        sys.exit(1)

    fetchers = build_fetchers(cfg)
    aggregator = Aggregator(fetchers)
    data = aggregator.run()

    out_cfg = cfg.get("output", {})
    writer = JsonWriter(
        output_dir=out_cfg.get("dir", "output"),
        filename_template=out_cfg.get("filename", "aggregated_{date}.json"),
    )
    output_path = writer.write(data)

    logger.info(f"=== 完成！输出文件: {output_path} ===")


if __name__ == "__main__":
    main()
