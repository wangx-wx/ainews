"""
fetchers/reddit_fetcher.py
使用 PRAW 官方库抓取 Reddit 热帖。
需要在 config.yaml 中配置 client_id / client_secret。
"""

import logging
from datetime import datetime, timezone
from typing import List

import praw
from praw.exceptions import PRAWException

from fetchers.base import BaseFetcher
from models.article import RedditItem

logger = logging.getLogger(__name__)


class RedditFetcher(BaseFetcher):

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        user_agent: str,
        subreddits: List[str],
        sort: str = "hot",
        limit_per_sub: int = 5,
    ):
        self._subreddits = subreddits
        self._sort = sort
        self._limit = limit_per_sub
        self._reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )

    @property
    def source_name(self) -> str:
        return "reddit"

    def fetch(self) -> List[RedditItem]:
        all_items: List[RedditItem] = []

        for sub_name in self._subreddits:
            items = self._fetch_subreddit(sub_name)
            all_items.extend(items)

        logger.info(f"[Reddit] 全部版块共抓取 {len(all_items)} 条")
        return all_items

    # ------------------------------------------------------------------ #

    def _fetch_subreddit(self, sub_name: str) -> List[RedditItem]:
        logger.info(f"[Reddit] 正在抓取: r/{sub_name} ({self._sort})")
        try:
            subreddit = self._reddit.subreddit(sub_name)
            posts = self._get_posts(subreddit)
        except PRAWException as e:
            logger.error(f"[Reddit] r/{sub_name} 请求失败: {e}")
            return []

        items = []
        for post in posts:
            try:
                items.append(self._to_item(sub_name, post))
            except Exception as e:
                logger.warning(f"[Reddit] 条目解析失败: {e}")

        logger.info(f"[Reddit] r/{sub_name} 成功抓取 {len(items)} 条")
        return items

    def _get_posts(self, subreddit):
        """根据 sort 策略获取帖子列表"""
        sort_map = {
            "hot": subreddit.hot,
            "new": subreddit.new,
            "top": subreddit.top,
        }
        fetch_fn = sort_map.get(self._sort, subreddit.hot)
        return list(fetch_fn(limit=self._limit))

    @staticmethod
    def _to_item(sub_name: str, post) -> RedditItem:
        published = datetime.fromtimestamp(post.created_utc, tz=timezone.utc).strftime("%Y-%m-%d")
        # 外链帖子用 post.url，自发帖用 permalink
        url = post.url if not post.is_self else f"https://www.reddit.com{post.permalink}"

        return RedditItem(
            subreddit=f"r/{sub_name}",
            title=post.title.strip(),
            url=url,
            score=post.score,
            comments=post.num_comments,
            published=published,
        )
