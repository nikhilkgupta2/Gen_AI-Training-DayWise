from pydantic import BaseModel
from typing import Optional

class FeedbackBase(BaseModel):
    user_id: int
    title: str
    description: str

class FeedbackCreate(FeedbackBase):
    pass

class FeedbackUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class Feedback(FeedbackBase):
    id: int

    class Config:
        from_attributes = True
