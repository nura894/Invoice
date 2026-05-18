from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.reusable.database import Base



class User(Base):
    __tablename__= "users"

    id = Column(Integer, primary_key=True, index=True)
    name= Column(String, nullable=False)
    email = Column(String, nullable = False, unique=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable = False)
    is_active = Column(Boolean, default = True)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    
    products = relationship("Product", back_populates="added_by")
    categories = relationship("Category", back_populates="created_by_user")




class AdminRefreshToken(Base):
    __tablename__ = "admin_refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    role = Column(String, nullable= False)
    token = Column(String, nullable=False)  # hashed token
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

    user = relationship("User")  
   
   
   
    
class Customer(Base):
    __tablename__ = "customers"
    
    
    id              = Column(Integer, primary_key=True, index=True)

    name            = Column(String(100), nullable=False)
    phone           = Column(String(15),  nullable=False, unique=True)
    email           = Column(String(100), nullable=False, unique= True)
    hashed_password = Column(String(255), nullable=False)
    is_active       = Column(Boolean, default=True)
    
    company_name    = Column(String(150), nullable=False)
    gst_number      = Column(String(20),  nullable=True)
    address         = Column(Text,        nullable=False)
    city            = Column(String(50),  nullable=False)
    state           = Column(String(50),  nullable=False)
    pincode         = Column(String(10),  nullable=True)

    created_at      = Column(DateTime, default=datetime.now(timezone.utc))

    orders          = relationship("Order", back_populates="customer")   
    
    
    
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"))
    token = Column(String, nullable=False)  # hashed token
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

    user = relationship("Customer")      
    
    
    
            
class Category(Base):
    
    __tablename__= "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable = False, unique=True)
    description = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc)) 
    
    products= relationship("Product", back_populates="category")
    created_by_user = relationship("User", back_populates="categories")
    

class Product(Base):
    __tablename__ =  "products"
    
    id = Column(Integer, primary_key=True, index= True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    name = Column(String(150), nullable= False)
    image_url   = Column(String, nullable=False)
    description= Column(Text, nullable=False)
    price = Column(Float, nullable= False) 
    unit = Column(String(20), nullable= False)
    stock = Column(Float, default= 10)
    gst_rate = Column(Float, default=0)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    category = relationship("Category", back_populates="products")
    added_by = relationship("User", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")
    
    
    
class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True , index=  True)
    customer_id = Column(Integer , ForeignKey("customers.id", ondelete="CASCADE"), nullable = False)
    total = Column(Float, nullable= False)
    gst_total = Column(Float, nullable=False)
    grand_total = Column(Float, nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    created_at= Column(DateTime, default= datetime.now(timezone.utc))
    
    customer= relationship("Customer", back_populates="orders")
    
    items = relationship("OrderItem", back_populates= "order")
    invoice= relationship("Invoice", back_populates= "order", uselist=False)
    
    
class OrderItem(Base):
    __tablename__  = "order_items"    
    
    id = Column(Integer,primary_key= True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="SET NULL"),  nullable=True)
    quantity = Column(Float, nullable = False)
    price= Column(Float, nullable= False)
    gst_rate= Column(Float, nullable= False)
    total = Column(Float, nullable=False)
    
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")    
    
    
    
class Invoice(Base):
    __tablename__ = "invoice"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.id', ondelete="CASCADE"), nullable=False)
    invoice_no = Column(unique=True, nullable= False)
    total = Column(Float, nullable=False)
    gst_total   = Column(Float, nullable=False)
    grand_total = Column(Float, nullable=False)
    pdf_url     = Column( nullable=True)
    created_at  = Column(DateTime, default=datetime.now(timezone.utc))

    order       = relationship("Order",  back_populates="invoice")
    customer    = relationship("Customer")