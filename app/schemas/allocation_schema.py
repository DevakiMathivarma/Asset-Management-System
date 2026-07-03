from pydantic import BaseModel,ConfigDict,Field
from datetime import date
from typing import Optional


# base allocation schema
class AllocationBaseSchema(BaseModel):
    asset_id:int=Field(...,gt=0)
    employee_id:int=Field(...,gt=0)
    assigned_date:date
    return_date:Optional[date]=None
    allocation_status:str


# allocation create schema
class AllocationCreateSchema(AllocationBaseSchema):
    pass


# allocation update schema
class AllocationUpdateSchema(BaseModel):
    return_date:Optional[date]=None
    allocation_status:Optional[str]=None


# allocation response schema
class AllocationAssetSchema(BaseModel):
    id:int
    asset_name:str
    asset_type:str
    asset_tag:str
    status:str

    model_config=ConfigDict(from_attributes=True)


class AllocationResponseSchema(AllocationBaseSchema):
    id:int
    asset:AllocationAssetSchema

    model_config=ConfigDict(from_attributes=True)