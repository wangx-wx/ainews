"""
fetchers/github_fetcher.py
抓取 GitHub Trending 热门项目。
使用 requests + BeautifulSoup4 解析页面。
"""

import logging
from typing import List, Optional

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from fetchers.base import BaseFetcher
from models.article import GithubItem

logger = logging.getLogger(__name__)


class GithubTrendingFetcher(BaseFetcher):

    BASE_URL = "https://github.com/trending"

    def __init__(self, language: str = "", since: str = "daily", limit: int = 10):
        self._language = language
        self._since = since
        self._limit = limit
        self._session = self._build_session()

    @property
    def source_name(self) -> str:
        return "github_trending"

    def fetch(self) -> List[GithubItem]:
        url = self._build_url()
        logger.info(f"[GitHub] 正在抓取: {url}")

        try:
            response = self._session.get(url, timeout=15, headers=self._headers())
            response.raise_for_status()
        except requests.RequestException as e:
            logger.error(f"[GitHub] 请求失败: {e}")
            return []

        return self._parse(response.text)

    # ------------------------------------------------------------------ #
    #  私有方法
    # ------------------------------------------------------------------ #

    @staticmethod
    def _build_session() -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def _build_url(self) -> str:
        url = self.BASE_URL
        if self._language:
            url += f"/{self._language}"
        url += f"?since={self._since}"
        return url

    @staticmethod
    def _headers() -> dict:
        return {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

    def _parse(self, html: str) -> List[GithubItem]:
        soup = BeautifulSoup(html, "html.parser")
        articles = soup.select("article.Box-row")

        if not articles:
            logger.warning(
                "[GitHub] 未匹配到任何 article.Box-row 元素，"
                "GitHub 页面结构可能已变更"
            )
            return []

        results = []
        for article in articles[: self._limit]:
            try:
                item = self._parse_article(article)
                if item:
                    results.append(item)
            except Exception as e:
                logger.warning(f"[GitHub] 解析单条数据失败: {e}")

        logger.info(f"[GitHub] 成功抓取 {len(results)} 条")
        return results

    @staticmethod
    def _parse_article(article) -> Optional[GithubItem]:
        # 仓库名称 & URL
        h2 = article.select_one("h2 a")
        if not h2:
            return None
        repo_path = h2["href"].strip("/")
        title = repo_path
        url = f"https://github.com/{repo_path}"

        # 描述
        desc_el = article.select_one("p")
        description = desc_el.get_text(strip=True) if desc_el else ""

        # 编程语言
        lang_el = article.select_one("[itemprop='programmingLanguage']")
        language = lang_el.get_text(strip=True) if lang_el else ""

        # 总 Star 数
        star_el = article.select("a.Link--muted")
        stars = 0
        if len(star_el) >= 1:
            stars = _parse_number(star_el[0].get_text(strip=True))

        # 今日新增 Star
        today_el = article.select_one("span.d-inline-block.float-sm-right")
        today_stars = 0
        if today_el:
            today_stars = _parse_number(today_el.get_text(strip=True))

        return GithubItem(
            title=title,
            url=url,
            description=description,
            language=language,
            stars=stars,
            today_stars=today_stars,
        )


def _parse_number(text: str) -> int:
    """将 '1,234 stars' 或 '312 stars today' 转为整数"""
    cleaned = "".join(c for c in text if c.isdigit())
    return int(cleaned) if cleaned else 0
