from sqlalchemy.orm import sessionmaker

from student_api.db.engine import db_engine

localsession = sessionmaker(bind=db_engine, autoflush=True, expire_on_commit=True)


def get_db():
    db = localsession()
    try:
        yield db
    finally:
        db.close()
