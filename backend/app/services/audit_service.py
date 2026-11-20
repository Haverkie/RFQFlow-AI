import uuid
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.audit import AuditLog


class AuditService:
    @staticmethod
    def log(
        db: Session,
        organization_id: uuid.UUID,
        action: str,
        entity_type: str,
        change_summary: str,
        user_id: Optional[uuid.UUID] = None,
        entity_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None
    ) -> AuditLog:
        audit_entry = AuditLog(
            organization_id=organization_id,
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id else None,
            change_summary=change_summary,
            details=details or {},
            ip_address=ip_address
        )
        db.add(audit_entry)
        db.commit()
        return audit_entry
