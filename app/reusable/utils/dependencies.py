from fastapi import Depends ,HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError, ExpiredSignatureError
from sqlalchemy.orm import Session
from app.reusable.database import get_db
from app.reusable.models.models import User, Customer
from app.reusable.utils.config import  SECRET_KEY, ALGORITHM

admin_oauth2_scheme= OAuth2PasswordBearer(tokenUrl="/admin/login")

def get_current_admin(
        token: str= Depends(admin_oauth2_scheme),
        db: Session= Depends(get_db)
):
    try:
        payload= jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])  #Recreate signature
        
        if payload.get("type") !="access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
            
        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code= status.HTTP_401_UNAUTHORIZED,
                detail= "Invalid token"
            )
        
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="TOKEN_EXPIRED"
        )

    
    except JWTError:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= "Invalid token"
        )    
    
    user= db.query(User).filter(
        User.id== int(user_id)
    ).first()

    if user is None:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= "User not found"
        )
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")    
    
    return user


#---------for role based dependencies-----------

def require_admin(user: User = Depends(get_current_admin)):
    if user.role!= "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not allowed")
    return user



def require_staff(user:User = Depends(get_current_admin)):
    if user.role!= "staff":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not allowed")
    return user



def require_admin_or_staff(user: User = Depends(get_current_admin)):
    if user.role not in ["admin","staff"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not allowed")
    return user     



#------for customer--------------
oauth2_scheme= OAuth2PasswordBearer(tokenUrl="/customer/login")


def get_current_user(
        token: str= Depends(oauth2_scheme),
        db: Session= Depends(get_db)
):
    try:
        payload= jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])  #Recreate signature
        
        if payload.get("type") !="access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
            
        user_id: str = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code= status.HTTP_401_UNAUTHORIZED,
                detail= "Invalid token"
            )
        
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="TOKEN_EXPIRED"
        )

    
    except JWTError:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= "Invalid token"
        )    
    
    user= db.query(Customer).filter(
        Customer.id== int(user_id)
    ).first()

    if user is None:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= "User not found"
        )
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")    
    
    return user

