from fastapi import FastAPI
from app.reusable.database import engine
from app.reusable.database import Base
from app.reusable.router.files import categories, products, orders,invoices
from app.reusable.router.files.user import manage_orders, user_auth, see_invoices
from app.reusable.router.files.customer import customer_auth
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

app = FastAPI(title= "Invoice mail")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
def root():
    return {"status": "API running"}


app.include_router(customer_auth.router)
app.include_router(manage_orders.router)
app.include_router(user_auth.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(categories.router)
app.include_router(invoices.router)
app.include_router(see_invoices.router)



