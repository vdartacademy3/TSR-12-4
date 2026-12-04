
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class PropertyRecord(Base):
    __tablename__ = "property_records"

    id = Column(Integer, primary_key=True, index=True)
    property_reference = Column(String(100), nullable=True, index=True)
    source_filename = Column(String(255), nullable=True)
    ocr_data = Column(JSON, nullable=False)
    government_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ComparisonRecord(Base):
    __tablename__ = "comparison_records"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("property_records.id"))
    field_name = Column(String(255), nullable=False)
    ocr_value = Column(Text, nullable=True)
    government_value = Column(Text, nullable=True)
    match_status = Column(String(100), nullable=False)
    similarity_score = Column(String(20), nullable=True)
    explanation = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    property = relationship("PropertyRecord")


class Agency(Base):
    __tablename__ = "agencies"

    id = Column(Integer, primary_key=True, index=True)
    agency_name = Column(String(255), unique=True, nullable=False)
    report_format = Column(String(50), default="PDF")
    created_at = Column(DateTime, default=datetime.utcnow)
