from app.reusable.models.models import User
from fastapi import APIRouter, HTTPException, status, Depends
from app.reusable.schemas.customer_schemas import CategoryOut, CategoryCreate
from app.reusable.database import get_db
from sqlalchemy.orm import Session
from app.reusable.utils.dependencies import require_admin
from app.reusable.models.models import Category

#admin creates category

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("/", response_model=CategoryOut, status_code=status.HTTP_200_OK)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    existing = db.query(Category).filter(Category.name == data.name).first()
    
    if existing:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail= "category already exist")
    
    category = Category(
        name = data.name,
        description = data.description,
        created_by = current_user.id
    )
    
    db.add(category)
    db.commit()
    db.refresh(category)
    
    return category




@router.get("/", response_model=list[CategoryOut])
def get_categories(
    db: Session = Depends(get_db),
):
    categories = db.query(Category).all()
    
    return categories




@router.get("/{category_id}", response_model=CategoryOut)
def get_category(
    category_id: int ,
    db: Session = Depends(get_db)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    
    if not category:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Not found"
        )
    
    return category  




@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT) 
def delete_category(
    category_id : int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    
    category= db.query(Category).filter(Category.id == category_id).first()
    
    if not category:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND,
                            details="category not found")
        
    if category.products:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail= "Cannot delete category with existing products"
        )  
          
    db.delete(category)
    db.commit()
    return {"message": "Category deleted successfully"}


