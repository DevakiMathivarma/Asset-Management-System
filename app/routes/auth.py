from fastapi import APIRouter,Depends,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.auth_schema import RegisterSchema,LoginSchema,UserResponseSchema,TokenSchema
from app.services.auth_service import register_service,login_service


router=APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# register employee
@router.post("/register",response_model=UserResponseSchema,status_code=status.HTTP_201_CREATED)
def register(user:RegisterSchema,db:Session=Depends(get_db)):
    return register_service(user,db)


# login user
@router.post("/login",response_model=TokenSchema)
def login(user:LoginSchema,db:Session=Depends(get_db)):
    return login_service(user,db)