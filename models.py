from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class BinAnalyticsSnapshots(Base):
    __tablename__ = "bin_analytics_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bin_id = Column(Integer)
    snapshot_date = Column(String)
    total_requests = Column(Integer)
    get_count = Column(Integer)
    post_count = Column(Integer)
    put_count = Column(Integer)
    patch_count = Column(Integer)
    delete_count = Column(Integer)
    options_count = Column(Integer)
    head_count = Column(Integer)
    avg_size_bytes = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Bins(Base):
    __tablename__ = "bins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    endpoint_token = Column(String)
    is_active = Column(Integer)
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class CapturedRequests(Base):
    __tablename__ = "captured_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bin_id = Column(Integer)
    method = Column(String)
    path = Column(String)
    query_params = Column(String, nullable=True)
    headers = Column(String)
    body_raw = Column(String, nullable=True)
    body_parsed = Column(String, nullable=True)
    content_type = Column(String, nullable=True)
    caller_ip = Column(String)
    size_bytes = Column(Integer)
    received_at_dt = Column(DateTime, server_default=text_sql("now()"))


class CustomResponses(Base):
    __tablename__ = "custom_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bin_id = Column(Integer)
    status_code = Column(Integer)
    headers = Column(String, nullable=True)
    body = Column(String, nullable=True)
    content_type = Column(String)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RequestTags(Base):
    __tablename__ = "request_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    captured_request_id = Column(Integer)
    tag = Column(String)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


