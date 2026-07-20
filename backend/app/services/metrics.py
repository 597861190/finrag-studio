"""系统统计服务."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass(slots=True)
class ActivityRecord:
    """最近活动记录."""

    title: str
    detail: str
    status: str
    timestamp: str


@dataclass(slots=True)
class QualitySnapshot:
    """质量快照."""

    recall: float = 0.0
    mrr: float = 0.0
    citation_accuracy: float = 0.0
    faithfulness: float = 0.0


@dataclass
class MetricsService:
    """记录简单运行指标."""

    query_count: int = 0
    evaluation_count: int = 0
    evaluation_scores: list[float] = field(default_factory=list)
    recent_activity: list[ActivityRecord] = field(default_factory=list)
    quality_snapshot: QualitySnapshot = field(default_factory=QualitySnapshot)
    last_sync_at: str = ""

    def record_query(
        self,
        title: str = "Research session completed",
        detail: str = "Processed a knowledge-grounded request.",
    ) -> None:
        self.query_count += 1
        self.record_activity(title=title, detail=detail, status="completed")

    def record_evaluation(
        self,
        score: float,
        *,
        retrieval_score: float = 0.0,
        citation_score: float = 0.0,
        faithfulness: float = 0.0,
        mrr: float = 0.0,
    ) -> None:
        self.evaluation_count += 1
        self.evaluation_scores.append(score)
        self.quality_snapshot = QualitySnapshot(
            recall=round(retrieval_score, 4),
            mrr=round(mrr, 4),
            citation_accuracy=round(citation_score, 4),
            faithfulness=round(faithfulness, 4),
        )
        self.record_activity(
            title="Quality evaluation completed",
            detail="Updated retrieval quality and citation monitoring metrics.",
            status="completed",
        )

    def record_activity(self, title: str, detail: str, status: str = "completed") -> None:
        """记录最近活动."""

        event = ActivityRecord(
            title=title,
            detail=detail,
            status=status,
            timestamp=_utc_now(),
        )
        self.last_sync_at = event.timestamp
        self.recent_activity.insert(0, event)
        del self.recent_activity[8:]

    @property
    def average_evaluation_score(self) -> float:
        if not self.evaluation_scores:
            return 0.0
        return round(sum(self.evaluation_scores) / len(self.evaluation_scores), 4)
