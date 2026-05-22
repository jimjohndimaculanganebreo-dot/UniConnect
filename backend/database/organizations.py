from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class Organization(Base):
    __tablename__ = 'organizations'
    
    OrgID = Column(Integer, primary_key=True)
    OrgName = Column(String(100), nullable=False)
    Department = Column(String(50))
    Description = Column(Text)
    Logo = Column(String(255))
    Requirements = Column(Text, default="N/A")

    announcements = relationship("Announcement", backref="organization", cascade="all, delete-orphan")
    events = relationship("Event", backref="organization", cascade="all, delete-orphan")
    members = relationship("Membership", back_populates="organization", cascade="all, delete-orphan")


class Announcement(Base):
    __tablename__ = 'announcements'

    AnnouncementID = Column(Integer, primary_key=True)
    OrgID = Column(Integer, ForeignKey('organizations.OrgID', ondelete="CASCADE"))
    AnnouncementTitle = Column(String(200))
    AnnouncementContent = Column(Text)
    AnnouncementDate = Column(Date)


class Event(Base):
    __tablename__ = 'events'

    EventID = Column(Integer, primary_key=True)
    OrgID = Column(Integer, ForeignKey('organizations.OrgID', ondelete="CASCADE"))
    EventTitle = Column(String(200), nullable=False)
    EventDescription = Column(Text)
    EventDate = Column(Date, nullable=False)