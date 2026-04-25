from app.db.base import Base
from app.db.session import engine
from app.models import audit_log, prediction, report, upload, user  # noqa: F401


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
