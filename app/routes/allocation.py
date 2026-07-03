from fastapi import APIRouter,Depends,status,Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.allocation_schema import AllocationCreateSchema,AllocationUpdateSchema,AllocationResponseSchema
from app.services.allocation_service import create_allocation_service,get_all_allocations_service,get_allocation_by_id_service,update_allocation_service,get_my_assets_service
from app.utils.auth import admin_required,employee_required


router=APIRouter(prefix="/allocations",tags=["Allocations"])


# create allocation
@router.post("",response_model=AllocationResponseSchema,status_code=status.HTTP_201_CREATED)
def create_allocation(allocation:AllocationCreateSchema,db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return create_allocation_service(allocation,db)


# get all allocations
@router.get("",response_model=list[AllocationResponseSchema],status_code=status.HTTP_200_OK)
def get_all_allocations(page:int=Query(1,ge=1),limit:int=Query(10,ge=1),db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return get_all_allocations_service(page,limit,db)

# get logged in employee assigned assets
@router.get("/my-assets",response_model=list[AllocationResponseSchema],status_code=status.HTTP_200_OK)
def get_my_assets(db:Session=Depends(get_db),current_user=Depends(employee_required)):
    return get_my_assets_service(current_user.id,db)

# get allocation by id
@router.get("/{allocation_id}",response_model=AllocationResponseSchema,status_code=status.HTTP_200_OK)
def get_allocation_by_id(allocation_id:int,db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return get_allocation_by_id_service(allocation_id,db)


# update allocation
@router.put("/{allocation_id}",response_model=AllocationResponseSchema,status_code=status.HTTP_200_OK)
def update_allocation(allocation_id:int,allocation:AllocationUpdateSchema,db:Session=Depends(get_db),current_user=Depends(admin_required)):
    return update_allocation_service(allocation_id,allocation,db)


