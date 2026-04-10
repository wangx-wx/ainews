"""
fetchers/base.py
所有 Fetcher 的抽象基类，定义统一接口。
"""

from abc import ABC, abstractmethod
from typing import List, Any


class BaseFetcher(ABC):
    """
    每个平台的 Fetcher 必须继承此类并实现 fetch() 方法。
    fetch() 返回对应平台的数据列表，类型由子类声明。
    """

    @abstractmethod
    def fetch(self) -> List[Any]:
        """抓取数据，返回数据列表"""
        pass

    @property
    @abstractmethod
    def source_name(self) -> str:
        """数据源名称，用于日志和 JSON key"""
        pass
