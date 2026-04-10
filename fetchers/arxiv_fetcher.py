"""
fetchers/arxiv_fetcher.py
使用官方 arxiv 库抓取最新论文。
"""

import logging
from typing import List

import arxiv

from fetchers.base import BaseFetcher
from models.article import ArxivItem

logger = logging.getLogger(__name__)


class ArxivFetcher(BaseFetcher):

    def __init__(self, categories: List[str], max_results: int = 10, sort_by: str = "submittedDate"):
        self._categories = categories
        self._max_results = max_results
        self._sort_by = self._resolve_sort(sort_by)
        self._client = arxiv.Client()

    @property
    def source_name(self) -> str:
        return "arxiv"

    def fetch(self) -> List[ArxivItem]:
        query = " OR ".join(f"cat:{cat}" for cat in self._categories)
        logger.info(f"[arXiv] 查询: {query}")

        try:
            search = arxiv.Search(
                query=query,
                max_results=self._max_results,
                sort_by=self._sort_by,
                sort_order=arxiv.SortOrder.Descending,
            )
            results = list(self._client.results(search))
        except Exception as e:
            logger.error(f"[arXiv] 请求失败: {e}")
            return []

        items = [self._to_item(r) for r in results]
        logger.info(f"[arXiv] 成功抓取 {len(items)} 条")
        return items

    # ------------------------------------------------------------------ #

    @staticmethod
    def _to_item(result: arxiv.Result) -> ArxivItem:
        return ArxivItem(
            title=result.title.strip(),
            url=result.entry_id,
            summary=result.summary.replace("\n", " ").strip(),
            authors=[a.name for a in result.authors],
            published=result.published.strftime("%Y-%m-%d"),
            category=result.primary_category,
        )

    @staticmethod
    def _resolve_sort(sort_by: str) -> arxiv.SortCriterion:
        mapping = {
            "submittedDate": arxiv.SortCriterion.SubmittedDate,
            "relevance": arxiv.SortCriterion.Relevance,
            "lastUpdatedDate": arxiv.SortCriterion.LastUpdatedDate,
        }
        return mapping.get(sort_by, arxiv.SortCriterion.SubmittedDate)
