from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from app.reusable.schemas.schemas import UserCreate,UserResponse
from app.reusable.database import get_db
from datetime import datetime, timedelta, timezone
from jose import jwt, ExpiredSignatureError, JWTError
from app.reusable.utils.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES,REFRESH_TOKEN_EXPIRE_DAYS
from sqlalchemy.orm import Session
from app.reusable.models.models import User, AdminRefreshToken
from app.reusable.utils.security import  hash_password, verify_password
from fastapi.security import OAuth2PasswordRequestForm
from app.reusable.utils.dependencies import require_admin

router  = APIRouter(prefix='/admin', tags=['Users'])

# -----------------admin login---------------
@router.post('/login')
def admin_login(
    response: Response,
    db: Session = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends()):
    
    
    try:
        user= db.query(User).filter(
            User.email == form_data.username
        ).first()
        
        if not user:
            raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail= "Invalid credentials"
            )
            
        if not verify_password(form_data.password, user.hashed_password):
            raise HTTPException(
                status_code= status.HTTP_401_UNAUTHORIZED,
                detail = "invalid credentials"
            )   
            
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

        payload = {
            "sub": str(user.id),
            "exp": expire,
            "role": user.role,
            "type": "access",
        }

        access_token = jwt.encode(
            payload,
            SECRET_KEY,
            algorithm=ALGORITHM
        )  

        #deletion of previous refresh token of user
        
        db.query(AdminRefreshToken).filter(
        AdminRefreshToken.user_id == user.id
        ).delete()

        db.commit()
        
        refresh_expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

        refresh_payload = {
            "sub": str(user.id),
            "exp": refresh_expire,
            "role": user.role,       
            "type": "refresh"
        }

        refresh_token = jwt.encode(
            refresh_payload,
            SECRET_KEY,
            algorithm=ALGORITHM
        )

        hashed_refresh_token = hash_password(refresh_token)

        db_token = AdminRefreshToken(
            user_id= user.id,
            role = user.role,
            token=hashed_refresh_token,
            expires_at=refresh_expire
        )
        
        db.add(db_token)
        db.commit()

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,
            samesite="lax"
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
        
        
    except HTTPException as e:
        raise e
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Something went wrong')
    
    
    


#-----------register new user--------------


@router.post('/register', response_model= UserResponse)
def create_user(user: UserCreate, 
                db:Session= Depends(get_db),
                admin = Depends(require_admin)
                ):
    
    try:
        existing_user = db.query(User).filter(
            User.email== user.email
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail= "email already registered"
            )    
        
        
        new_user = User(
            name = user.name,
            email= user.email,
            hashed_password = hash_password(user.password),
            role = user.role    #only staff and accountant
        )

        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    
    except HTTPException as e:
        raise e
    
    except Exception as e:
        raise HTTPException(
            status_code= status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail= "something went wrong"
        )


#---------refresh token----------------

@router.post("/refresh")
def refresh_token(request : Request, response: Response, db:Session = Depends(get_db)):
    
    token = request.cookies.get("refresh_token")
    
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid token")
        
    try:
        payload  = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Invalid token")
            
        user_id = int(payload.get("sub"))  
         
        
        db_tokens = db.query(AdminRefreshToken).filter(
            AdminRefreshToken.user_id == user_id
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

        jwt_role = payload.get("role")
        if jwt_role != valid_token.role:
            raise HTTPException(
                status_code =401, detail="Invalid token"
            )

        new_payload = {
            "sub": str(user_id),
            "role": jwt_role,
            "type" : "access",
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
           


#------------logout-------------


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
        
        db_tokens = db.query(AdminRefreshToken).filter(
            AdminRefreshToken.user_id == user_id
        ).all()

        valid_token = None

        for t in db_tokens:
            if verify_password(token, t.token):
                valid_token = t
                break

        if not valid_token:
            raise HTTPException(status_code=401, detail="Token not found")

        jwt_role = payload.get("role")
        if jwt_role != valid_token.role:
            raise HTTPException(
                status_code =401, detail="Invalid token"
            )
        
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
    
           