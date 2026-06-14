from datetime import datetime
from typing import Any, Dict, List, Optional


class PipelineMetrics:
    def __init__(self) -> None:
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        self.stages: Dict[str, Dict[str, Any]] = {}

    def start(self) -> None:
        self.start_time = datetime.now()

    def stop(self) -> None:
        self.end_time = datetime.now()

    def record_stage(self, name: str, row_count: int, duration_sec: float, status: str = "success") -> None:
        self.stages[name] = {
            "row_count": row_count,
            "duration_sec": round(duration_sec, 2),
            "status": status,
            "timestamp": datetime.now().isoformat(),
        }

    @property
    def total_duration(self) -> Optional[float]:
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None

    def summary(self) -> Dict[str, Any]:
        return {
            "start": self.start_time.isoformat() if self.start_time else None,
            "end": self.end_time.isoformat() if self.end_time else None,
            "total_duration_sec": self.total_duration,
            "stages": self.stages,
            "total_rows": sum(
                s.get("row_count", 0) for s in self.stages.values() if s.get("row_count")
            ),
        }
