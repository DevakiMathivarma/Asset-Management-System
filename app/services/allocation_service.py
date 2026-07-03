from fastapi import HTTPException,status
from sqlalchemy.orm import Session,joinedload
import logging

from app.models import User,UserRole,Asset,Allocation,AllocationStatus
from app.schemas.allocation_schema import AllocationCreateSchema,AllocationUpdateSchema


# logger configuration
logger=logging.getLogger(__name__)


# create asset allocation
def create_allocation_service(allocation:AllocationCreateSchema,db:Session):

    logger.info(f"creating allocation for asset id : {allocation.asset_id}")

    asset=db.query(Asset).filter(Asset.id==allocation.asset_id,Asset.is_deleted==False).first()

    if not asset:
        logger.warning(f"asset not found : {allocation.asset_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Asset not found")

    employee=db.query(User).filter(User.id==allocation.employee_id,User.is_active==True).first()

    if not employee:
        logger.warning(f"employee not found : {allocation.employee_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Employee not found")

    if employee.role!=UserRole.EMPLOYEE:
        logger.warning(f"user is not an employee : {allocation.employee_id}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Selected user is not an employee")

    active_allocation=db.query(Allocation).filter(Allocation.asset_id==allocation.asset_id,Allocation.allocation_status==AllocationStatus.ASSIGNED).first()

    if active_allocation:
        logger.warning(f"asset already assigned : {allocation.asset_id}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Asset is already assigned")

    new_allocation=Allocation(
        asset_id=allocation.asset_id,
        employee_id=allocation.employee_id,
        assigned_date=allocation.assigned_date,
        return_date=allocation.return_date,
        allocation_status=allocation.allocation_status
    )

    db.add(new_allocation)
    db.commit()
    db.refresh(new_allocation)

    logger.info(f"allocation created successfully with id : {new_allocation.id}")

    return new_allocation


# get all allocations
def get_all_allocations_service(page:int=1,limit:int=10,db:Session=None):

    logger.info("fetching all allocations")

    allocations=db.query(Allocation).options(joinedload(Allocation.asset),joinedload(Allocation.employee)).offset((page-1)*limit).limit(limit).all()

    logger.info(f"total allocations returned : {len(allocations)}")

    return allocations

# get allocation by id
def get_allocation_by_id_service(allocation_id:int,db:Session):

    logger.info(f"fetching allocation with id : {allocation_id}")

    allocation=db.query(Allocation).options(joinedload(Allocation.asset),joinedload(Allocation.employee)).filter(Allocation.id==allocation_id).first()

    if not allocation:
        logger.warning(f"allocation not found : {allocation_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Allocation not found")

    logger.info(f"allocation fetched successfully : {allocation_id}")

    return allocation

# update allocation
def update_allocation_service(allocation_id:int,allocation:AllocationUpdateSchema,db:Session):

    logger.info(f"updating allocation with id : {allocation_id}")

    existing_allocation=db.query(Allocation).options(joinedload(Allocation.asset),joinedload(Allocation.employee)).filter(Allocation.id==allocation_id).first()

    if not existing_allocation:
        logger.warning(f"allocation not found : {allocation_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Allocation not found")

    if existing_allocation.allocation_status in [AllocationStatus.RETURNED,AllocationStatus.LOST]:
        logger.warning(f"allocation already completed : {allocation_id}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Allocation has already been completed")

    update_data=allocation.model_dump(exclude_unset=True)

    if "allocation_status" in update_data:

        if update_data["allocation_status"] not in [AllocationStatus.RETURNED,AllocationStatus.LOST]:
            logger.warning("invalid allocation status")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Allocation status can only be updated to Returned or Lost")

        if update_data["allocation_status"]==AllocationStatus.RETURNED:

            if "return_date" not in update_data or update_data["return_date"] is None:
                logger.warning("return date is required")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Return date is required when returning an asset")

            if update_data["return_date"]<existing_allocation.assigned_date:
                logger.warning("invalid return date")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Return date cannot be earlier than assigned date")

    for key,value in update_data.items():
        setattr(existing_allocation,key,value)

    db.commit()
    db.refresh(existing_allocation)

    logger.info(f"allocation updated successfully : {allocation_id}")

    return existing_allocation


# get logged in employee assigned assets
def get_my_assets_service(employee_id:int,db:Session):

    logger.info(f"fetching assigned assets for employee id : {employee_id}")

    allocations=db.query(Allocation).options(joinedload(Allocation.asset)).filter(Allocation.employee_id==employee_id,Allocation.allocation_status==AllocationStatus.ASSIGNED).all()

    logger.info(f"assigned assets count : {len(allocations)}")

    return allocations