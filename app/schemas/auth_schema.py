from pydantic import BaseModel,EmailStr,ConfigDict


# user registration schema
class RegisterSchema(BaseModel):
    name:str
    email:EmailStr
    password:str


# user login schema
class LoginSchema(BaseModel):
    email:EmailStr
    password:str


# user response schema
class UserResponseSchema(BaseModel):
    id:int
    name:str
    email:EmailStr
    role:str

    model_config=ConfigDict(from_attributes=True)


# token response schema
class TokenSchema(BaseModel):
    access_token:str
    token_type:str="bearer"