from pydantic import BaseModel,ConfigDict,Field
from datetime import date
from typing import Optional


# base asset schema
class AssetBaseSchema(BaseModel):
    asset_name:str=Field(...,min_length=2,max_length=150)
    asset_type:str=Field(...,min_length=2,max_length=100)
    asset_tag:str=Field(...,min_length=2,max_length=100)
    purchase_date:date
    status:str


# asset create schema
class AssetCreateSchema(AssetBaseSchema):
    pass


# asset update schema
class AssetUpdateSchema(BaseModel):
    asset_name:Optional[str]=Field(None,min_length=2,max_length=150)
    asset_type:Optional[str]=Field(None,min_length=2,max_length=100)
    asset_tag:Optional[str]=Field(None,min_length=2,max_length=100)
    purchase_date:Optional[date]=None
    status:Optional[str]=None


# asset response schema
class AssetResponseSchema(AssetBaseSchema):
    id:int

    model_config=ConfigDict(from_attributes=True)