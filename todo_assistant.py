from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from datetime import date, datetime, time, timedelta
from typing import Optional


WEEKDAY_MAP = {
    "一": 0,
    "二": 1,
    "三": 2,
    "四": 3,
    "五": 4,
    "六": 5,
    "日": 6,
    "天": 6,
}

TIME_HINTS = {
    "早上": 8,
    "上午": 9,
    "中午": 12,
    "下午": 15,
    "晚上": 20,
    "今晚": 20,
}


@dataclass
class TodoItem:
    title: str
    due_date: Optional[str]
    due_time: Optional[str]
    priority: str
    original_text: str


class TodoParser:
    """Simple Chinese text -> calendar todo parser."""

    def __init__(self, base_date: Optional[date] = None) -> None:
        self.base_date = base_date or datetime.now().date()

    def parse(self, text: str) -> TodoItem:
        text = text.strip()
        if not text:
            raise ValueError("输入文本不能为空")

        due_date = self._extract_date(text)
        due_time = self._extract_time(text)
        priority = self._extract_priority(text)
        title = self._extract_title(text)

        return TodoItem(
            title=title,
            due_date=due_date.isoformat() if due_date else None,
            due_time=due_time.strftime("%H:%M") if due_time else None,
            priority=priority,
            original_text=text,
        )

    def _extract_date(self, text: str) -> Optional[date]:
        if "今天" in text:
            return self.base_date
        if "明天" in text:
            return self.base_date + timedelta(days=1)
        if "后天" in text:
            return self.base_date + timedelta(days=2)

        day_after_tomorrow_match = re.search(r"(\d+)天后", text)
        if day_after_tomorrow_match:
            days = int(day_after_tomorrow_match.group(1))
            return self.base_date + timedelta(days=days)

        next_week_match = re.search(r"下周([一二三四五六日天])", text)
        if next_week_match:
            target_weekday = WEEKDAY_MAP[next_week_match.group(1)]
            current_weekday = self.base_date.weekday()
            delta = (target_weekday - current_weekday) % 7 + 7
            return self.base_date + timedelta(days=delta)

        explicit_match = re.search(r"(\d{1,2})月(\d{1,2})[日号]?", text)
        if explicit_match:
            month, day = map(int, explicit_match.groups())
            year = self.base_date.year
            try_date = date(year, month, day)
            if try_date < self.base_date:
                try_date = date(year + 1, month, day)
            return try_date

        return None

    def _extract_time(self, text: str) -> Optional[time]:
        hm_match = re.search(r"(\d{1,2})[:：点](\d{1,2})?", text)
        hint_hour = None
        for hint, hour in TIME_HINTS.items():
            if hint in text:
                hint_hour = hour
                break

        if hm_match:
            hour = int(hm_match.group(1))
            minute_str = hm_match.group(2)
            minute = int(minute_str) if minute_str else 0
            if hint_hour is not None and hour <= 12 and hint_hour >= 12:
                hour += 12 if hour < 12 else 0
            if 0 <= hour < 24 and 0 <= minute < 60:
                return time(hour=hour, minute=minute)

        if hint_hour is not None:
            return time(hour=hint_hour, minute=0)

        return None

    def _extract_priority(self, text: str) -> str:
        if any(k in text for k in ["紧急", "马上", "尽快", "今天必须"]):
            return "high"
        if any(k in text for k in ["可选", "有空", "不急"]):
            return "low"
        return "medium"

    def _extract_title(self, text: str) -> str:
        cleaned = text
        for token in ["今天", "明天", "后天", "下周", "早上", "上午", "中午", "下午", "晚上", "今晚"]:
            cleaned = cleaned.replace(token, "")

        cleaned = re.sub(r"\d+天后", "", cleaned)
        cleaned = re.sub(r"\d{1,2}月\d{1,2}[日号]?", "", cleaned)
        cleaned = re.sub(r"\d{1,2}[:：点]\d{0,2}", "", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip(" ，。,.！!？?")

        return cleaned or "未命名待办"


def build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="日历待办助手：输入文本自动生成待办")
    parser.add_argument("text", help="例如：明天下午3点开项目周会")
    parser.add_argument("--pretty", action="store_true", help="格式化 JSON 输出")
    return parser


def main() -> None:
    args = build_cli().parse_args()
    parser = TodoParser()
    item = parser.parse(args.text)
    payload = asdict(item)
    if args.pretty:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(payload, ensure_ascii=False))


if __name__ == "__main__":
    main()
