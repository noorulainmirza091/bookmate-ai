from datetime import datetime
from pydantic import BaseModel, Field

class AppointmentCreate(BaseModel):
    business_id: int
    service_id: int
    provider_id: int
    customer_name: str = Field(min_length=2, max_length=120)
    customer_phone: str = Field(min_length=5, max_length=40)
    customer_email: str = ""
    start_at: datetime
    notes: str = ""
    source: str = "website"

class ChatRequest(BaseModel):
    message: str
    session_id: str = "web-demo"
    business_id: int = 1
    customer_phone: str = ""
    customer_name: str = ""

class StatusUpdate(BaseModel):
    status: str
