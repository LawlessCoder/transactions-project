from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

class Task(BaseModel):
    id: str
    name: str
    status: Literal["pending", "processing", "completed", "failed"] = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    metadata: Optional[dict] = None

    class Config:
        from_attributes = True
