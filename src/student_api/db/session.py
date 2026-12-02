from sqlalchemy.orm import sessionmaker

from student_api.db.engine import db_engine

session_maker = sessionmaker(bind=db_engine, autoflush=True, expire_on_commit=True)


def get_db():
    db = session_maker()
    try:
        yield db
    finally:
        db.close()
