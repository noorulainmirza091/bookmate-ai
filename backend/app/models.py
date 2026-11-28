from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field

class Business(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    category: str = "General services"
    description: str = ""
    timezone: str = "Asia/Karachi"
    email: str = ""
    phone: str = ""
    active: bool = True

class Service(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    business_id: int = Field(index=True, foreign_key="business.id")
    name: str
    description: str = ""
    duration_minutes: int = 30
    price: float = 0
    active: bool = True

class Provider(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    business_id: int = Field(index=True, foreign_key="business.id")
    name: str
    role: str = "Service provider"
    active: bool = True

class AvailabilityRule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    provider_id: int = Field(index=True, foreign_key="provider.id")
    weekday: int
    start_time: str = "09:00"
    end_time: str = "17:00"
    slot_minutes: int = 30

class Customer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    phone: str = Field(index=True)
    email: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Appointment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    business_id: int = Field(index=True, foreign_key="business.id")
    service_id: int = Field(foreign_key="service.id")
    provider_id: int = Field(foreign_key="provider.id")
    customer_id: int = Field(foreign_key="customer.id")
    start_at: datetime = Field(index=True)
    end_at: datetime
    status: str = "confirmed"
    source: str = "website"
    notes: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
