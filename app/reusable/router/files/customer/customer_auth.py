from app.reusable.models.models import Customer, RefreshToken
from app.reusable.utils.security import verify_password, hash_password
from fastapi import APIRouter , Depends, HTTPException, status , Response, Request, HTTPException
from app.reusable.schemas.customer_schemas import CustomerCreate, CustomerOut 
from sqlalchemy.orm import Session
from jose import jwt, ExpiredSignatureError , JWTError
from app.reusable.database import get_db
from fastapi.security import OAuth2PasswordRequestForm
from app.reusable.models.models import User
from datetime import datetime, timedelta, timezone
from app.reusable.utils.config import ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, REFRESH_TOKEN_EXPIRE_DAYS, SECRET_KEY


router = APIRouter(prefix="/customer", tags=["Customers"])


@router.post("/register", response_model=CustomerOut)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db)
):
    
    try:
        existing_customer = db.query(Customer).filter(
            Customer.email == customer.email
        ).first()
        
        if existing_customer:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                details= "already exist"
            )
            
        new_customer = Customer(
            name = customer.name,
            phone = customer.phone,
            email = customer.email,
            hashed_password = hash_password(customer.password),
            company_name = customer.company_name,
            gst_number = customer.gst_number,
            address = customer.address,
            city= customer.city,
            state = customer.state,
            pincode = customer.pincode
        )    
        
        db.add(new_customer)
        db.commit()
        db.refresh(new_customer)
        
        return new_customer
    
    except HTTPException as e:
        raise e
    
    except Exception as e:
        raise HTTPException(
            status_code= status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail= "Something went wrong"
        )
        
        
#----------login----------

@router.post("/login")
def customer_login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(
            User.email== form_data.username
        ).first()
        
        if not user:
            raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail = "Invalid credentials"
            )
            
        if not verify_password(form_data.password, user.hashed_password):
            raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail = "Invalid credentials"
            )   
            
            
        expire = datetime.now(timezone.utc) + timedelta(
            minutes= ACCESS_TOKEN_EXPIRE_MINUTES
        )
        
        payload = {
            "sub" : str(user.id),
            "exp" : expire,
            "type": "access",
        }
        
        access_token = jwt.encode(
            payload, 
            SECRET_KEY,
            algorithm = ALGORITHM
        )    
        
        db.query(RefreshToken).filter(
            RefreshToken.user_id == user.id
        ).delete()
        
        db.commit()
        
        refresh_expire = datetime.now(timezone.utc) + timedelta(day = REFRESH_TOKEN_EXPIRE_DAYS)
        
        refresh_payload ={
            "sub" : str(user.id),
            "exp": refresh_expire,
            "type": "refresh"
        }
        
        refresh_token = jwt.encode(
            refresh_payload,
            SECRET_KEY,
            algorithm= ALGORITHM
        )
        
        hashed_refresh_token = hash_password(refresh_token)
        
        db_token = RefreshToken(
            user_id = user.id,
            token = hashed_refresh_token,
            expires_at = refresh_expire
        )
        
        db.add(db_token)
        db.commit()
        
        response.set_cookie(
            key="refresh_token",
            value = refresh_token,
            httponly= True,
            secure = False,
            samesite= "lax"
        )
        
        return {
            "access_token" : access_token,
            "token_type" : "access"
        }
     
    except HTTPException as e:
        raise e
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Something went wrong'
        )    
        
        

@router.post("/refresh")
def refresh_token(request : Request, response: Response, db:Session = Depends(get_db)):
    
    token = request.cookies.get("refresh_token")
    
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid token")
        
    try:
        payload  = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        if payload.get("type") == "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Invalid token")
            
        user_id = int(payload.get("sub"))  
          
        
        db_tokens = db.query(RefreshToken).filter(
            RefreshToken.user_id == user_id
        ).all()

        valid_token =None
        
        for t in db_tokens:
            if verify_password(token, t.token):
                valid_token = t
                break

        if not valid_token:
            raise HTTPException(status_code=401, detail="Token not found")
        
        expires_at = valid_token.expires_at.replace(tzinfo=timezone.utc)
        
        if expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=401, detail="Token expired")

        new_payload = {
            "sub": user_id,
            "token_type" : "access",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        }
        
        new_access_token = jwt.encode(new_payload, SECRET_KEY, algorithm=ALGORITHM)
       
        return {
            "message": "Token refreshed",
            "access_token": new_access_token
        }

    except ExpiredSignatureError:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= 'TOKEN_EXPIRED'
        )        
        
    except JWTError:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= 'Invalid Token'
        )  
        
    except HTTPException as e:
        raise e
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Something went wrong'
        )
             
             
             
#--------------logout--------




@router.post("/logout")
def logout(
    request : Request,
    response : Response,
    db: Session = Depends(get_db)):
    try:
        token = request.cookies.get("refresh_token")

        if not token:
            raise HTTPException(status_code=401, detail="No token found")

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid refresh token")

        user_id = payload.get("sub")
        
        db_tokens = db.query(RefreshToken).filter(
            RefreshToken.user_id == user_id
        ).all()

        valid_token = None

        for t in db_tokens:
            if verify_password(token, t.token):
                valid_token = t
                break

        if not valid_token:
            raise HTTPException(status_code=401, detail="Token not found")

        
        db.delete(valid_token)
        db.commit()

        response.delete_cookie("refresh_token")
        
        return {
            "message": "Logged out successfully"
        }

    
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Token has expired'
        )  
        
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid token'
        )  
       
    except HTTPException as e:
        raise e    
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Something went wrong'
        )        
    
          

