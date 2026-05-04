from sqlalchemy import Column, String, Text, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class URLModel(Base):
    __tablename__ = "urls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url = Column(Text, unique=True, nullable=False)

    status = Column(String, default="pending")  # pending, processing, done, failed

    lastmod = Column(DateTime, nullable=True)
    last_crawled = Column(DateTime, nullable=True)

    retry_count = Column(Integer, default=0)
    error = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)