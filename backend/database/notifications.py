from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Date
from .base import Base
from datetime import datetime

class Notification(Base):
    __tablename__ = 'notifications'
    NotifID = Column(Integer, primary_key=True)
    UserID = Column(Integer, ForeignKey('users.UserID'))
    Content = Column(String(255), nullable=False)
    CreatedAt = Column(DateTime, default=datetime.utcnow)
    IsRead = Column(Boolean, default=False)

