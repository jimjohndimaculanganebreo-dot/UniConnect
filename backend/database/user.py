from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from .base import Base

class User(Base):
    __tablename__ = 'users'
    
    UserID = Column(Integer, primary_key=True)
    FirstName = Column(String(50), nullable=False)
    LastName = Column(String(50), nullable=False)
    Email = Column(String(100), unique=True, nullable=False)
    Password = Column(String(255), nullable=False)
    Program = Column(String(100)) 
    Department = Column(String(50)) 
    IsGlobalStaff = Column(Integer, default=0) # 1 for Staff, 0 for Student

    memberships = relationship("Membership", back_populates="user")

    @property
    def is_staff(self):
        return self.IsGlobalStaff == 1