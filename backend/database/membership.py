from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class Membership(Base):
    __tablename__ = 'memberships'

    MembershipID = Column(Integer, primary_key=True)
    UserID = Column(Integer, ForeignKey('users.UserID'))
    OrgID = Column(Integer, ForeignKey('organizations.OrgID'))

    Status = Column(String(50), default='Pending')
    Role = Column(String(50), default='Member')

    # This stores the link/text submitted by the applicant
    Submission = Column(Text)

    user = relationship("User")
    organization = relationship("Organization", back_populates="members")