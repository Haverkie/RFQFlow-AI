from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.organization import Organization
from app.schemas.organization import OrganizationResponse, OrganizationUpdate
from app.dependencies import get_current_user, get_current_admin
from app.services.audit_service import AuditService

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("/organization", response_model=OrganizationResponse)
def get_organization_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    org = db.query(Organization).filter(Organization.id == current_user.organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.put("/organization", response_model=OrganizationResponse)
def update_organization_profile(
    data: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    org = db.query(Organization).filter(Organization.id == current_admin.organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(org, field, val)

    db.commit()
    db.refresh(org)

    AuditService.log(
        db,
        organization_id=org.id,
        user_id=current_admin.id,
        action="update_organization_settings",
        entity_type="organization",
        entity_id=str(org.id),
        change_summary="Updated organization profile and quotation defaults"
    )
    return org
