"""
fetchers/hackernews_fetcher.py
使用 Hacker News 官方 API 抓取热门帖子。
API 文档: https://github.com/HackerNews/API
"""

import logging
from datetime import datetime, timezone
from typing import List

import requests

from fetchers.base import BaseFetcher
from models.article import HackerNewsItem

logger = logging.getLogger(__name__)

HN_API_BASE = "https://hacker-news.firebaseio.com/v0"


class HackerNewsFetcher(BaseFetcher):

    def __init__(self, limit: int = 10):
        self._limit = limit
        self._session = requests.Session()

    @property
    def source_name(self) -> str:
        return "hacker_news"

    def fetch(self) -> List[HackerNewsItem]:
        story_ids = self._fetch_top_story_ids()
        if not story_ids:
            return []

        items = []
        for story_id in story_ids[: self._limit]:
            try:
                item = self._fetch_story(story_id)
                if item:
                    items.append(item)
            except Exception as e:
                logger.warning(f"[HN] 解析条目 {story_id} 失败: {e}")

        logger.info(f"[HN] 成功抓取 {len(items)} 条")
        return items

    # ------------------------------------------------------------------ #

    def _fetch_top_story_ids(self) -> List[int]:
        url = f"{HN_API_BASE}/topstories.json"
        try:
            resp = self._session.get(url, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            logger.error(f"[HN] 获取热门列表失败: {e}")
            return []

    def _fetch_story(self, story_id: int) -> HackerNewsItem:
        url = f"{HN_API_BASE}/item/{story_id}.json"
        resp = self._session.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        published = datetime.fromtimestamp(data["time"], tz=timezone.utc).strftime("%Y-%m-%d")

        return HackerNewsItem(
            title=data.get("title", "").strip(),
            url=data.get("url", f"https://news.ycombinator.com/item?id={story_id}"),
            author=data.get("by", ""),
            score=data.get("score", 0),
            comments=data.get("descendants", 0),
            published=published,
        )
