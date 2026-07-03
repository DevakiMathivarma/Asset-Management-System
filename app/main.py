from fastapi import FastAPI
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import logging
import os

from app.db import Base,engine,SessionLocal
from app.models import User,UserRole
from app.routes.auth import router as auth_router
from app.routes.asset import router as asset_router
from app.routes.allocation import router as allocation_router
from app.utils.auth import hash_password


# load environment variables
load_dotenv()


# logging configuration
logging.basicConfig(level=logging.INFO,format="%(asctime)s - %(levelname)s - %(message)s")
logger=logging.getLogger(__name__)


# create database tables
Base.metadata.create_all(bind=engine)


# create fastapi application
app=FastAPI(title="Asset Management System",version="1.0.0")


# create default admin
def create_default_admin():

    db:Session=SessionLocal()

    try:

        admin=db.query(User).filter(User.role==UserRole.ADMIN).first()

        if admin:
            logger.info("default admin already exists")
            return

        default_admin=User(
            name=os.getenv("ADMIN_NAME"),
            email=os.getenv("ADMIN_EMAIL"),
            password=hash_password(os.getenv("ADMIN_PASSWORD")),
            role=UserRole.ADMIN
        )

        db.add(default_admin)
        db.commit()

        logger.info("default admin created successfully")

    except Exception as e:

        db.rollback()

        logger.error(f"error while creating default admin : {e}")

    finally:

        db.close()


create_default_admin()



# root endpoint
@app.get("/")
def home():
    return {"message":"Asset Management System API is running"}


# include routers
app.include_router(auth_router)
app.include_router(asset_router)
app.include_router(allocation_router)