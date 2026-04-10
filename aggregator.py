"""
aggregator.py
调度所有 Fetcher，汇总结果。
"""

import logging
from dataclasses import asdict
from typing import Dict, List, Any

from fetchers.base import BaseFetcher

logger = logging.getLogger(__name__)


class Aggregator:

    def __init__(self, fetchers: List[BaseFetcher]):
        self._fetchers = fetchers

    def run(self) -> Dict[str, List[Any]]:
        """
        依次执行所有 fetcher，返回按 source_name 分组的结果字典。
        单个 fetcher 失败不影响其他 fetcher 继续执行。
        """
        result: Dict[str, List[Any]] = {}

        for fetcher in self._fetchers:
            name = fetcher.source_name
            logger.info(f"▶ 开始抓取: {name}")
            try:
                items = fetcher.fetch()
                result[name] = [asdict(item) for item in items]
                logger.info(f"✔ {name} 完成，共 {len(items)} 条")
            except Exception as e:
                logger.error(f"✘ {name} 抓取异常: {e}", exc_info=True)
                result[name] = []

        return result
