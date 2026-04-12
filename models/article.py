"""
models/article.py
统一的数据结构定义，所有平台的抓取结果都映射到这些数据类。
"""

from dataclasses import dataclass
from typing import List


@dataclass
class GithubItem:
    title: str
    url: str
    description: str
    language: str
    stars: int
    today_stars: int


@dataclass
class ArxivItem:
    title: str
    url: str
    summary: str
    authors: List[str]
    published: str
    category: str


@dataclass
class RssItem:
    source_name: str
    title: str
    url: str
    summary: str
    published: str


@dataclass
class HackerNewsItem:
    title: str
    url: str
    author: str
    score: int
    comments: int
    published: str
