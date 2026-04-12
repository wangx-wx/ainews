"""
writer.py
将聚合结果写出为 JSON 文件。
"""

import json
import logging
import os
from datetime import datetime, timezone, timedelta
from typing import Dict, Any

logger = logging.getLogger(__name__)


class JsonWriter:

    def __init__(self, output_dir: str, filename_template: str):
        self._output_dir = output_dir
        self._filename_template = filename_template

    def write(self, data: Dict[str, Any]) -> str:
        """
        写入 JSON 文件，返回最终文件路径。
        """
        os.makedirs(self._output_dir, exist_ok=True)

        now = datetime.now(timezone(timedelta(hours=8)))
        filename = self._filename_template.replace(
            "{date}", now.strftime("%Y%m%d_%H%M%S")
        )
        filepath = os.path.join(self._output_dir, filename)

        payload = {
            "generated_at": now.isoformat(),
            "sources": data,
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        logger.info(f"✔ JSON 已写出: {filepath}")
        return filepath
