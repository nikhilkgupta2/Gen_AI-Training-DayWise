from sqlalchemy import Column, Integer, String, Text
from database import Base

class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    title = Column(String(255), index=True)
    description = Column(Text, nullable=False)
