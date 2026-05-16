from app.reusable.models.models import User
from fastapi import APIRouter, HTTPException, status, Depends
from app.reusable.schemas.customer_schemas import OrderOut, OrderCreate, InvoiceOut
from app.reusable.database import get_db
from sqlalchemy.orm import Session
from app.reusable.models.models import Order, Product, Customer,Invoice, OrderItem
from app.reusable.utils.dependencies import get_current_user
from datetime import datetime, timezone

router= APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(
    data: OrderCreate,
    db:   Session  = Depends(get_db),
    current_customer: Customer = Depends(get_current_user)
):
    if not data.items:
        raise HTTPException(status_code=400, detail="Order must have at least one item")

    total     = 0.0
    gst_total = 0.0
    order_items = []

    for item in data.items:
        # fetch product
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404,
                                detail=f"Product {item.product_id} not found")

        # check stock
        if product.stock < item.quantity:
            raise HTTPException(status_code=400,
                                detail=f"Insufficient stock for {product.name}")

        # calculate totals
        item_total = product.price * item.quantity
        item_gst   = item_total * (product.gst_rate / 100)

        total     += item_total
        gst_total += item_gst

        order_items.append(OrderItem(
            product_id = product.id,
            quantity   = item.quantity,
            price      = product.price,
            gst_rate   = product.gst_rate,
            total      = item_total + item_gst
        ))

        # deduct stock
        product.stock -= item.quantity

    grand_total = total + gst_total

    # create order
    order = Order(
        customer_id = current_customer.id,
        total       = round(total, 2),
        gst_total   = round(gst_total, 2),
        grand_total = round(grand_total, 2),
        items       = order_items
    )
    db.add(order)
    db.flush()  # get order.id without committing yet

    # create invoice
    invoice_no = f"INV-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{order.id}"
    invoice = Invoice(
        order_id    = order.id,
        customer_id = current_customer.id,
        invoice_no  = invoice_no,
        total       = order.total,
        gst_total   = order.gst_total,
        grand_total = order.grand_total
    )
    db.add(invoice)
    db.commit()
    db.refresh(order)
    return order



@router.get("/", response_model=list[OrderOut])
def get_my_orders(
    db:Session = Depends(get_db),
    current_customer : Customer = Depends(get_current_user)
):
    return db.query(Order).filter(Order.customer_id == current_customer.id).all()



@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id : int,
    db: Session = Depends(get_db),
    current_customer : Customer = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.customer_id == current_customer.id).first()
    
    if not order:
        raise HTTPException(status_code =404, detail="Order not found")
    
    return order




