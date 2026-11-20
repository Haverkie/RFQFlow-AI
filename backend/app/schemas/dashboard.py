from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class MetricCard(BaseModel):
    title: str
    value: str
    change: Optional[str] = None
    subtext: Optional[str] = None


class MonthlyTrend(BaseModel):
    month: str
    count: int
    total_value: Decimal


class RecentActivityItem(BaseModel):
    id: str
    entity_type: str
    entity_id: str
    title: str
    subtitle: str
    timestamp: datetime
    status: Optional[str] = None


class DashboardMetricsResponse(BaseModel):
    total_rfqs: int
    rfqs_awaiting_review: int
    draft_quotations: int
    quotations_pending_approval: int
    quotations_sent: int
    accepted_quotations: int
    rejected_expired_quotations: int
    total_quoted_value: Decimal
    average_processing_time_hours: float
    monthly_trends: List[MonthlyTrend]
    recent_activity: List[RecentActivityItem]
