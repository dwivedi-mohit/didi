from dataclasses import dataclass, field
from typing import Dict, List, Optional

import pandas as pd
from loguru import logger


@dataclass
class QualityResult:
    table: str
    checks: List[dict] = field(default_factory=list)
    row_count: int = 0
    passed: bool = False
    null_counts: Dict[str, int] = field(default_factory=dict)
    duplicate_count: int = 0
    errors: List[str] = field(default_factory=list)


class DataQualityChecker:
    def __init__(self, fail_fast: bool = False, max_null_rate: float = 0.01) -> None:
        self.fail_fast = fail_fast
        self.max_null_rate = max_null_rate

    def check_all(self, tables: Dict[str, pd.DataFrame]) -> Dict[str, QualityResult]:
        results = {}
        for name, df in tables.items():
            result = self.check_table(name, df)
            results[name] = result
            if self.fail_fast and not result.passed:
                logger.error(f"Quality check failed on {name}, stopping")
                break
        return results

    def check_table(self, name: str, df: pd.DataFrame) -> QualityResult:
        result = QualityResult(table=name, row_count=len(df))
        self._check_row_count(result, df)
        self._check_nulls(result, df)
        self._check_duplicates(result, df)
        result.passed = len(result.errors) == 0
        if result.passed:
            logger.info(f"Quality OK: {name} ({result.row_count} rows)")
        else:
            logger.warning(f"Quality FAILED: {name} - {len(result.errors)} issues")
        return result

    def _check_row_count(self, result: QualityResult, df: pd.DataFrame) -> None:
        result.checks.append({"check": "row_count", "value": len(df)})
        if df.empty:
            result.errors.append("Table is empty")

    def _check_nulls(self, result: QualityResult, df: pd.DataFrame) -> None:
        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                result.null_counts[col] = null_count
                rate = null_count / len(df)
                if rate > self.max_null_rate:
                    result.errors.append(f"Column '{col}' has {null_count} nulls ({rate:.1%})")
                result.checks.append({
                    "check": f"null_rate_{col}",
                    "value": rate,
                    "threshold": self.max_null_rate,
                })

    def _check_duplicates(self, result: QualityResult, df: pd.DataFrame) -> None:
        dupes = df.duplicated().sum()
        result.duplicate_count = dupes
        if dupes > 0:
            result.errors.append(f"Found {dupes} duplicate rows")
        result.checks.append({"check": "duplicate_count", "value": dupes})
