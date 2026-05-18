from fastapi import APIRouter, Depends, HTTPException, Request
from app.reusable.models.models import Order
from app.reusable.schemas.customer_schemas import OrderOut, OrderUpdate
from sqlalchemy.orm import Session
from app.reusable.database import get_db
from app.reusable.utils.dependencies import require_admin



router  = APIRouter(prefix='/admin/orders', tags=['Users'])

@router.get("/all", response_model=list[OrderOut])
def get_all_orders(
    request: Request,
    db: Session = Depends(get_db),
    admin = Depends(require_admin)
):
   
    return db.query(Order).all()





@router.patch("/{order_id}", response_model=OrderOut)
def update_order_status(
    order_id: int,
    data:     OrderUpdate,
    db:       Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    allowed_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    if data.status not in allowed_statuses:
        raise HTTPException(status_code=400,
                            detail=f"Status must be one of {allowed_statuses}")

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # if cancelling, restore stock
    if data.status == "cancelled" and order.status != "cancelled":
        for item in order.items:
            if item.product:  # product might be deleted (SET NULL)
                item.product.stock += item.quantity


    order.status = data.status
    db.commit()
    db.refresh(order)
    return order
