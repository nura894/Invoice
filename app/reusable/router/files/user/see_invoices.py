from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.reusable.database import get_db
from app.reusable.models.models import Invoice, User
from app.reusable.utils.dependencies import  require_admin_or_staff
from app.reusable.schemas.customer_schemas import InvoiceOut



router  = APIRouter(prefix='/admin', tags=['Users'])

@router.get("/invoices", response_model=list[InvoiceOut])
def get_all_invoices(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    return db.query(Invoice).all()



@router.get("/invoice/{invoice_id}", response_model=InvoiceOut)
def get_invoice_by_id(
    invoice_id: int,
    db:         Session = Depends(get_db),
    current_user: User  = Depends(require_admin_or_staff)
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    return invoice