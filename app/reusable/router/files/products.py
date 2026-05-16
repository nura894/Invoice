from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from sqlalchemy.orm import Session
from jose import jwt, ExpiredSignatureError , JWTError
from app.reusable.database import get_db
from app.reusable.utils.dependencies import require_admin_or_staff
from app.reusable.schemas.customer_schemas import ProductOut
from app.reusable.models.models import User, Category, Product
from typing import Optional
import shutil, uuid, os

router = APIRouter(prefix='/products', tags=["Products"])

UPLOAD_DIR = "app/static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
async def create_product(
    name:        str   = Form(...),
    description: str   = Form(...),
    price:       float = Form(...),
    unit:        str   = Form(...),
    stock:       float = Form(...),
    gst_rate:    float = Form(...),
    category_id: int   = Form(...),
    image:       UploadFile = File(...),
    db:          Session = Depends(get_db),
    current_user: User  = Depends(require_admin_or_staff)
):
    
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    
    allowed_types = ["image/jpeg", "image/png", "image/webp"]
    if image.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Only jpeg, png, webp images allowed")

   
    ext      = image.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    path     = os.path.join(UPLOAD_DIR, filename)

    with open(path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    
    product = Product(
        name        = name,
        description = description,
        price       = price,
        unit        = unit,
        stock       = stock,
        gst_rate    = gst_rate,
        category_id = category_id,
        image_url   = f"/static/uploads/{filename}",
        created_by  = current_user.id
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/", response_model=list[ProductOut])
def get_products(
    category_id : Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    return query.all()    


@router.get("/{product_id}", response_model=ProductOut)
def get_product(
    product_id : int, 
    db: Session = Depends(get_db)
):
    
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code = 404 , detail="Product not found")

    return product



@router.delete("/{product_id}", status_code=status.HTTP_200_OK)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # delete image from disk
    image_path = product.image_url.lstrip("/")  # "/static/uploads/x.jpg" → "static/uploads/x.jpg"
    full_path  = os.path.join("app", image_path) # "app/static/uploads/x.jpg"
    
    if os.path.exists(full_path):
        os.remove(full_path)

    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}