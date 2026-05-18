# import os
# from dotenv import load_dotenv
# from reusable.database import SessionLocal , engine
# from reusable.models.models import Base,User
# from reusable.utils.security import hash_password


# load_dotenv()
# print('hey')
# def create_admin():
#     Base.metadata.create_all(bind=engine)
    
#     db= SessionLocal()
    
#     existing= db.query(User).filter(User.role=='admin').first()
#     if existing:
#         print("admin already exists")
#         db.close()
#         return 
    
#     admin = User(
#         name            = os.getenv("ADMIN_NAME"),
#         email           = os.getenv("ADMIN_EMAIL"),
#         hashed_password = hash_password(os.getenv("ADMIN_PASSWORD")),
#         role            = "admin"
#     )
    
#     db.add(admin)
#     db.commit()
#     db.close()


# if __name__ == "__main__":
#     create_admin()