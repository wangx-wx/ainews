"""
fetchers/rss_fetcher.py
使用 feedparser 解析 RSS/Atom Feed。
"""

import html as html_lib
import logging
from typing import List, Dict

import feedparser
from bs4 import BeautifulSoup

from fetchers.base import BaseFetcher
from models.article import RssItem

logger = logging.getLogger(__name__)


class RssFetcher(BaseFetcher):

    def __init__(self, feeds: List[Dict[str, str]], limit_per_feed: int = 5):
        """
        :param feeds: [{"name": "TechCrunch", "url": "https://..."}, ...]
        :param limit_per_feed: 每个 Feed 最多取几条
        """
        self._feeds = feeds
        self._limit = limit_per_feed

    @property
    def source_name(self) -> str:
        return "rss"

    def fetch(self) -> List[RssItem]:
        all_items: List[RssItem] = []

        for feed_cfg in self._feeds:
            items = self._fetch_single(feed_cfg["name"], feed_cfg["url"])
            all_items.extend(items)

        logger.info(f"[RSS] 全部 Feed 共抓取 {len(all_items)} 条")
        return all_items

    # ------------------------------------------------------------------ #

    def _fetch_single(self, name: str, url: str) -> List[RssItem]:
        logger.info(f"[RSS] 正在解析: {name} -> {url}")

        parsed = feedparser.parse(url)

        if parsed.bozo and parsed.bozo_exception:
            # feedparser 对网络错误等严重问题会设置 bozo，但仍可能返回部分数据
            logger.warning(f"[RSS] Feed 格式异常 [{name}]: {parsed.bozo_exception}")
            if not parsed.entries:
                logger.error(f"[RSS] 无可用条目 [{name}]，跳过")
                return []

        items = []
        for entry in parsed.entries[: self._limit]:
            try:
                items.append(self._to_item(name, entry))
            except Exception as e:
                logger.warning(f"[RSS] 条目解析失败 [{name}]: {e}")

        logger.info(f"[RSS] [{name}] 成功解析 {len(items)} 条")
        return items

    @staticmethod
    def _to_item(source_name: str, entry) -> RssItem:
        # 摘要：优先取 summary，其次取 content
        summary = ""
        if hasattr(entry, "summary"):
            summary = entry.summary
        elif hasattr(entry, "content") and entry.content:
            summary = entry.content[0].get("value", "")
        summary = _strip_tags(summary)[:300]

        # 发布时间
        published = ""
        if hasattr(entry, "published"):
            published = entry.published
        elif hasattr(entry, "updated"):
            published = entry.updated

        return RssItem(
            source_name=source_name,
            title=entry.get("title", "").strip(),
            url=entry.get("link", ""),
            summary=summary.strip(),
            published=published,
        )


def _strip_tags(raw: str) -> str:
    """去除 HTML 标签并解码 HTML 实体"""
    text = BeautifulSoup(raw, "html.parser").get_text(separator=" ")
    return html_lib.unescape(text)
