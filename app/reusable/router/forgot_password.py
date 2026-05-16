# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session
# from datetime import datetime, timezone, timedelta
# from app.reusable.models import User
# from app.reusable.database import get_db
# from app.reusable.utils.security import hash_password
# from app.reusable.schemas import ResetPasswordRequest
# import secrets

# router = APIRouter(tags=["Reset password"])

# @router.post("/forgot-password")
# def forgot_password(email: str, db: Session = Depends(get_db)):
    
#     user = db.query(User).filter(User.email == email).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")

#     token = secrets.token_urlsafe(32)
#     expiry = datetime.now(timezone.utc) + timedelta(minutes=2)

#     user.reset_token = token
#     user.reset_token_expiry = expiry
#     db.commit()

#     reset_link = f"http://localhost:5173/reset-password?token={token}"

#     # Send email (pseudo)
#     print(f"Send this link: {reset_link}")

#     return {"message": "Password reset link sent"}







# @router.post("/reset-password")
# def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):

#     try:
#         token = data.token
#         new_password= data.password
#         user = db.query(User).filter(User.reset_token == token).first()

#         if not user:
#             raise HTTPException(status_code=400, detail="Invalid token")

#         if user.reset_token_expiry < datetime.now(timezone.utc):
#             raise HTTPException(status_code=400, detail="Token expired")

#         hashed_password = hash_password(new_password)

#         user.password = hashed_password
#         user.reset_token = None
#         user.reset_token_expiry = None

#         db.commit()

#         return {"message": "Password reset successful"}
    
#     except HTTPException :
#         raise
    
#     except Exception as e:
#         raise HTTPException(status_code=500, detail= 'smthg went wrong')