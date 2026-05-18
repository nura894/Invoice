from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.reusable.database import get_db
from app.reusable.models.models import  Order, Customer
from app.reusable.utils.dependencies import get_current_user
from app.reusable.schemas.customer_schemas import InvoiceOut

router = APIRouter(prefix="/invoices", tags=["Invoices"])



@router.get("/order/{order_id}", response_model=InvoiceOut)
def get_invoice(
    order_id: int,
    db:       Session  = Depends(get_db),
    current_customer: Customer = Depends(get_current_user)
):
   
    order = db.query(Order).filter(
        Order.id          == order_id,
        Order.customer_id == current_customer.id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if not order.invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    return order.invoice  



