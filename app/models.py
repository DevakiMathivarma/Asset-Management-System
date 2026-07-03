from sqlalchemy import Column,Integer,String,Boolean,Date,DateTime,Enum,ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db import Base


# user role enum
class UserRole(str,enum.Enum):
    ADMIN="Admin"
    EMPLOYEE="Employee"


# asset status enum
class AssetStatus(str,enum.Enum):
    AVAILABLE="Available"
    MAINTENANCE="Maintenance"
    DAMAGED="Damaged"


# allocation status enum
class AllocationStatus(str,enum.Enum):
    ASSIGNED="Assigned"
    RETURNED="Returned"
    LOST="Lost"


# user model
class User(Base):
    __tablename__="users"

    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(100),nullable=False)
    email=Column(String(150),unique=True,index=True,nullable=False)
    password=Column(String(255),nullable=False)
    role=Column(Enum(UserRole),default=UserRole.EMPLOYEE,nullable=False)
    is_active=Column(Boolean,default=True)
    created_at=Column(DateTime,default=datetime.utcnow)

    # relationship with allocation table
    allocations=relationship("Allocation",back_populates="employee",cascade="all, delete-orphan")


# asset model
class Asset(Base):
    __tablename__="assets"

    id=Column(Integer,primary_key=True,index=True)
    asset_name=Column(String(150),nullable=False)
    asset_type=Column(String(100),nullable=False)
    asset_tag=Column(String(100),unique=True,index=True,nullable=False)
    purchase_date=Column(Date,nullable=False)
    status=Column(Enum(AssetStatus),default=AssetStatus.AVAILABLE,nullable=False)
    is_deleted=Column(Boolean,default=False)
    created_at=Column(DateTime,default=datetime.utcnow)

    # relationship with allocation table
    allocations=relationship("Allocation",back_populates="asset",cascade="all, delete-orphan")


# allocation model
class Allocation(Base):
    __tablename__="allocations"

    id=Column(Integer,primary_key=True,index=True)
    asset_id=Column(Integer,ForeignKey("assets.id"),nullable=False)
    employee_id=Column(Integer,ForeignKey("users.id"),nullable=False)
    assigned_date=Column(Date,nullable=False)
    return_date=Column(Date,nullable=True)
    allocation_status=Column(Enum(AllocationStatus),default=AllocationStatus.ASSIGNED,nullable=False)

    # relationship with asset table
    asset=relationship("Asset",back_populates="allocations")

    # relationship with user table
    employee=relationship("User",back_populates="allocations")