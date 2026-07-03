from typing import Optional
from fastapi import APIRouter,Depends,status,Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.asset_schema import AssetCreateSchema,AssetUpdateSchema,AssetResponseSchema
from app.schemas.allocation_schema import AllocationResponseSchema
from app.services.asset_service import create_asset_service,get_all_assets_service,get_asset_by_id_service,update_asset_service,delete_asset_service
from app.utils.auth import get_current_user,admin_required,employee_required

router=APIRouter(prefix="/assets",tags=["Assets"])


# create asset
@router.post("",response_model=AssetResponseSchema,status_code=status.HTTP_201_CREATED)
def create_asset(asset:AssetCreateSchema,db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return create_asset_service(asset,db)


# get all assets
@router.get("",response_model=list[AssetResponseSchema],status_code=status.HTTP_200_OK)
def get_all_assets(search:Optional[str]=Query(None),status_filter:Optional[str]=Query(None),page:int=Query(1,ge=1),limit:int=Query(10,ge=1),db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return get_all_assets_service(search,status_filter,page,limit,db)


# get asset by id
@router.get("/{asset_id}",response_model=AssetResponseSchema,status_code=status.HTTP_200_OK)
def get_asset_by_id(asset_id:int,db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return get_asset_by_id_service(asset_id,db)


# update asset
@router.put("/{asset_id}",response_model=AssetResponseSchema,status_code=status.HTTP_200_OK)
def update_asset(asset_id:int,asset:AssetUpdateSchema,db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return update_asset_service(asset_id,asset,db)


# soft delete asset
@router.delete("/{asset_id}",status_code=status.HTTP_200_OK)
def delete_asset(asset_id:int,db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return delete_asset_service(asset_id,db)

