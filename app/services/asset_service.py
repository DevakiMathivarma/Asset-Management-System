from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from sqlalchemy import or_
import logging

from app.models import Asset,Allocation,AllocationStatus
from app.schemas.asset_schema import AssetCreateSchema,AssetUpdateSchema


# logger configuration
logger=logging.getLogger(__name__)


# create new asset
def create_asset_service(asset:AssetCreateSchema,db:Session):

    logger.info(f"creating asset with asset tag : {asset.asset_tag}")

    existing_asset=db.query(Asset).filter(Asset.asset_tag==asset.asset_tag,Asset.is_deleted==False).first()

    if existing_asset:
        logger.warning(f"asset tag already exists : {asset.asset_tag}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Asset tag already exists")

    new_asset=Asset(
        asset_name=asset.asset_name,
        asset_type=asset.asset_type,
        asset_tag=asset.asset_tag,
        purchase_date=asset.purchase_date,
        status=asset.status
    )

    db.add(new_asset)
    db.commit()
    db.refresh(new_asset)

    logger.info(f"asset created successfully with id : {new_asset.id}")

    return new_asset


# get all assets with search filter and pagination
def get_all_assets_service(search:str=None,status_filter:str=None,page:int=1,limit:int=10,db:Session=None):

    logger.info("fetching assets")

    query=db.query(Asset).filter(Asset.is_deleted==False)

    # search by asset name or asset tag
    if search:
        logger.info(f"search keyword : {search}")
        query=query.filter(or_(Asset.asset_name.ilike(f"%{search}%"),Asset.asset_tag.ilike(f"%{search}%")))

    # filter by asset status
    if status_filter:
        logger.info(f"filtering assets by status : {status_filter}")
        query=query.filter(Asset.status==status_filter)

    assets=query.offset((page-1)*limit).limit(limit).all()

    logger.info(f"total assets returned : {len(assets)}")

    return assets

# get asset by id
def get_asset_by_id_service(asset_id:int,db:Session):

    logger.info(f"fetching asset with id : {asset_id}")

    asset=db.query(Asset).filter(Asset.id==asset_id,Asset.is_deleted==False).first()

    if not asset:
        logger.warning(f"asset not found with id : {asset_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Asset not found")

    logger.info(f"asset fetched successfully with id : {asset_id}")

    return asset


# update asset
def update_asset_service(asset_id:int,asset:AssetUpdateSchema,db:Session):

    logger.info(f"updating asset with id : {asset_id}")

    existing_asset=db.query(Asset).filter(Asset.id==asset_id,Asset.is_deleted==False).first()

    if not existing_asset:
        logger.warning(f"asset not found with id : {asset_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Asset not found")

    if asset.asset_tag and asset.asset_tag!=existing_asset.asset_tag:

        duplicate_asset=db.query(Asset).filter(Asset.asset_tag==asset.asset_tag,Asset.is_deleted==False).first()

        if duplicate_asset:
            logger.warning(f"duplicate asset tag found : {asset.asset_tag}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Asset tag already exists")

    update_data=asset.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        setattr(existing_asset,key,value)

    db.commit()
    db.refresh(existing_asset)

    logger.info(f"asset updated successfully with id : {asset_id}")

    return existing_asset

# soft delete asset
def delete_asset_service(asset_id:int,db:Session):

    logger.info(f"deleting asset with id : {asset_id}")

    existing_asset=db.query(Asset).filter(Asset.id==asset_id,Asset.is_deleted==False).first()

    if not existing_asset:
        logger.warning(f"asset not found with id : {asset_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Asset not found")

    active_allocation=db.query(Allocation).filter(Allocation.asset_id==asset_id,Allocation.allocation_status==AllocationStatus.ASSIGNED).first()

    if active_allocation:
        logger.warning(f"asset with id {asset_id} is currently assigned and cannot be deleted")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Cannot delete an asset that is currently assigned")

    existing_asset.is_deleted=True

    db.commit()

    logger.info(f"asset soft deleted successfully with id : {asset_id}")

    return {"message":"Asset deleted successfully"}
