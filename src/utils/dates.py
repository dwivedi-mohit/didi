import re
from datetime import datetime
from typing import Optional, Tuple


class PeriodParser:
    PATTERN = re.compile(r"(\d{4})\s+P(\d{2})")

    @classmethod
    def parse(cls, period_str: str) -> Optional[Tuple[int, int]]:
        match = cls.PATTERN.match(period_str.strip())
        if match:
            return (int(match.group(1)), int(match.group(2)))
        return None

    @classmethod
    def to_date(cls, period_str: str, day: int = 1) -> Optional[datetime]:
        parsed = cls.parse(period_str)
        if parsed:
            year, month = parsed
            return datetime(year, month, day)
        return None

    @classmethod
    def format(cls, year: int, period: int) -> str:
        return f"{year} P{period:02d}"

    @classmethod
    def compare(cls, a: str, b: str) -> int:
        pa = cls.parse(a)
        pb = cls.parse(b)
        if not pa or not pb:
            raise ValueError(f"Cannot compare periods: {a}, {b}")
        return (pa[0] * 12 + pa[1]) - (pb[0] * 12 + pb[1])

    @classmethod
    def sort_key(cls, period_str: str) -> Tuple[int, int]:
        parsed = cls.parse(period_str)
        if not parsed:
            return (0, 0)
        return parsed
