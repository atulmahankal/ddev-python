from typing import Optional
from pydantic import BaseModel

# User Models
class UserBase(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    disabled: bool = False

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None

class User(UserBase):
    id: int

# Item Models
class ItemBase(BaseModel):
    title: str
    description: Optional[str] = None

class ItemCreate(ItemBase):
    owner_id: int

class ItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class Item(ItemBase):
    id: int
    owner_id: int

# Admin Models
class AdminBase(BaseModel):
    username: str
    permissions: str

class AdminCreate(AdminBase):
    pass

class AdminUpdate(BaseModel):
    permissions: Optional[str] = None

class Admin(AdminBase):
    id: int
