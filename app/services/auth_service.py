from fastapi import HTTPException,status
from sqlalchemy.orm import Session

from app.models import User,UserRole
from app.schemas.auth_schema import RegisterSchema,LoginSchema
from app.utils.auth import hash_password,verify_password,create_access_token


# register new employee
def register_service(user:RegisterSchema,db:Session):

    existing_user=db.query(User).filter(User.email==user.email).first()

    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email already registered")

    new_user=User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password),
        role=UserRole.EMPLOYEE
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# login user
def login_service(user:LoginSchema,db:Session):

    existing_user=db.query(User).filter(User.email==user.email).first()

    if not existing_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid email or password")

    if not verify_password(user.password,existing_user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid email or password")

    access_token=create_access_token({"user_id":existing_user.id})

    return {
        "access_token":access_token,
        "token_type":"bearer"
    }