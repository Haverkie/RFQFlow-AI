from datetime import datetime, timezone, timedelta
from typing import Optional, List
from decimal import Decimal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.user import User
from app.models.rfq import RFQ
from app.models.quotation import Quotation
from app.models.audit import AuditLog
from app.dependencies import get_current_user
from app.schemas.dashboard import DashboardMetricsResponse, MonthlyTrend, RecentActivityItem

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/metrics", response_model=DashboardMetricsResponse)
def get_dashboard_metrics(
    days: Optional[int] = Query(None, description="Filter metrics by last N days"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    org_id = current_user.organization_id

    rfq_q = db.query(RFQ).filter(RFQ.organization_id == org_id)
    quote_q = db.query(Quotation).filter(Quotation.organization_id == org_id)

    if days:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        rfq_q = rfq_q.filter(RFQ.created_at >= cutoff)
        quote_q = quote_q.filter(Quotation.created_at >= cutoff)

    total_rfqs = rfq_q.count()
    rfqs_awaiting_review = rfq_q.filter(RFQ.status.in_(["new", "extracted", "matching"])).count()

    draft_quotations = quote_q.filter(Quotation.status == "draft").count()
    quotations_pending_approval = quote_q.filter(Quotation.status == "pending_approval").count()
    quotations_sent = quote_q.filter(Quotation.status == "sent").count()
    accepted_quotations = quote_q.filter(Quotation.status == "accepted").count()
    rejected_expired_quotations = quote_q.filter(Quotation.status.in_(["rejected", "expired"])).count()

    # Total quoted value
    total_val = db.query(func.coalesce(func.sum(Quotation.grand_total_amount), 0)).filter(
        Quotation.organization_id == org_id,
        Quotation.status != "rejected"
    ).scalar() or Decimal("0.00")

    # Average processing time (RFQ creation to Quotation creation)
    quotes_with_rfqs = db.query(Quotation).filter(
        Quotation.organization_id == org_id,
        Quotation.rfq_id != None
    ).all()
    processing_times = []
    for q in quotes_with_rfqs:
        if q.rfq and q.rfq.created_at and q.created_at:
            delta = (q.created_at - q.rfq.created_at).total_seconds() / 3600.0
            if delta >= 0:
                processing_times.append(delta)
    avg_proc = round(sum(processing_times) / len(processing_times), 1) if processing_times else 0.0

    # Monthly trends (last 6 months)
    monthly_trends: List[MonthlyTrend] = []
    now = datetime.now(timezone.utc)
    for m in range(5, -1, -1):
        target_month_date = now - timedelta(days=m * 30)
        month_label = target_month_date.strftime("%b %Y")
        
        m_start = datetime(target_month_date.year, target_month_date.month, 1, tzinfo=timezone.utc)
        if target_month_date.month == 12:
            m_end = datetime(target_month_date.year + 1, 1, 1, tzinfo=timezone.utc)
        else:
            m_end = datetime(target_month_date.year, target_month_date.month + 1, 1, tzinfo=timezone.utc)

        m_count = db.query(Quotation).filter(
            Quotation.organization_id == org_id,
            Quotation.created_at >= m_start,
            Quotation.created_at < m_end
        ).count()

        m_sum = db.query(func.coalesce(func.sum(Quotation.grand_total_amount), 0)).filter(
            Quotation.organization_id == org_id,
            Quotation.created_at >= m_start,
            Quotation.created_at < m_end
        ).scalar() or Decimal("0.00")

        monthly_trends.append(MonthlyTrend(month=month_label, count=m_count, total_value=m_sum))

    # Recent activity
    recent_logs = db.query(AuditLog).filter(
        AuditLog.organization_id == org_id
    ).order_by(AuditLog.created_at.desc()).limit(8).all()

    recent_activity = [
        RecentActivityItem(
            id=str(log.id),
            entity_type=log.entity_type,
            entity_id=log.entity_id or "",
            title=f"{log.action.replace('_', ' ').capitalize()}: {log.entity_type}",
            subtitle=log.change_summary,
            timestamp=log.created_at,
            status=log.details.get("status") if log.details else None
        )
        for log in recent_logs
    ]

    return DashboardMetricsResponse(
        total_rfqs=total_rfqs,
        rfqs_awaiting_review=rfqs_awaiting_review,
        draft_quotations=draft_quotations,
        quotations_pending_approval=quotations_pending_approval,
        quotations_sent=quotations_sent,
        accepted_quotations=accepted_quotations,
        rejected_expired_quotations=rejected_expired_quotations,
        total_quoted_value=Decimal(str(total_val)),
        average_processing_time_hours=avg_proc,
        monthly_trends=monthly_trends,
        recent_activity=recent_activity
    )
