from .base import Base, engine, Session
from .user import User
from .organizations import Organization
from sqlalchemy import text, func

def init_db():
    Base.metadata.create_all(bind=engine)
    session = Session()
    
    try:
        # 1. Sync Schema (SQLite compatibility)
        alter_cmds = [
            "ALTER TABLE organizations ADD COLUMN Department VARCHAR(50)",
            "ALTER TABLE organizations ADD COLUMN Description TEXT",
            "ALTER TABLE organizations ADD COLUMN Logo VARCHAR(255)"
        ]
        for cmd in alter_cmds:
            try:
                session.execute(text(cmd))
                session.commit()
            except Exception:
                session.rollback()

        # 2. Hardcoded Staff (Plain Text)
        admin = session.query(User).filter(func.lower(User.Email) == "staff@uniconnect.com").first()
        if not admin:
            staff_user = User(
                FirstName="System",
                LastName="Administrator",
                Email="staff@uniconnect.com",
                Password="staff123", 
                Program="ADMIN",
                Department="CICS",
                IsGlobalStaff=1
            )
            session.add(staff_user)
            
            # Sample Organization
            sample_org = Organization(
                OrgName="CICS Spartans",
                Department="CICS",
                Description="Official student organization for CICS students.",
                Logo="spartan.png"
            )
            session.add(sample_org)
            session.commit()
            print("✅ Database Initialized with Plain-Text Staff")

    except Exception as e:
        print(f"❌ Init Error: {e}")
    finally:
        session.close()