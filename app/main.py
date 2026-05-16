from fastapi import FastAPI
from app.reusable.database import engine
from app.reusable.models import Base
from app.reusable.router.files import categories, products, orders
from app.reusable.router.files.user import manage_orders, user_auth
from app.reusable.router.files.customer import customer_auth
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title= "Invoice mail")

Base.metadata.create_all(bind=engine)


from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
def root():
    return {"status": "API running"}


app.include_router(customer_auth.router)
app.include_router(manage_orders.router)
app.include_router(user_auth.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(categories.router)





app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)