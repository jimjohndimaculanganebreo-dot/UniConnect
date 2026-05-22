from sqlalchemy import Column, Integer, String, Date, ForeignKey
from .base import Base

class OfficerRole(Base):
    __tablename__ = 'officer_roles'
    OfficerRoleID = Column(Integer, primary_key=True)
    MembershipID = Column(Integer, ForeignKey('memberships.MembershipID'))
    OrgID = Column(Integer, ForeignKey('organizations.OrgID'))
    Status = Column(String(20))
    DateApplied = Column(Date)
    RoleName = Column(String(50))
    RoleStart = Column(Date)
    RoleEnd = Column(Date)

