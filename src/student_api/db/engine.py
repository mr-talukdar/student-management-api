from sqlalchemy import create_engine

from student_api.core.config import settings

db_url = settings.DATABASE_URL.get_secret_value()
db_engine = create_engine(
    db_url,
    pool_size=5,
    max_overflow=5,
    pool_pre_ping=True,
    pool_timeout=30,
    pool_recycle=1800,
)
