import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

# Resolve paths
basedir = os.path.abspath(os.path.dirname(__file__))
project_root = os.path.dirname(os.path.dirname(basedir))
db_path = os.path.join(project_root, 'uniconnect.db')

# Engine setup
engine = create_engine(f'sqlite:///{db_path}', connect_args={"check_same_thread": False})

# CRITICAL: This makes the "CASCADE DELETE" actually work in SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

Session = sessionmaker(bind=engine)
Base = declarative_base()