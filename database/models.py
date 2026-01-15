"""SQLAlchemy models for database tables."""
from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from database.connection import Base


class Vehicle(Base):
    """Vehicle model."""
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    vin = Column(String(17), unique=True, index=True)
    make = Column(String(100))
    model = Column(String(100))
    year = Column(Integer)
    trim = Column(String(100))
    body_class = Column(String(100))
    engine_info = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    complaints = relationship("Complaint", back_populates="vehicle")


class ComplaintComponent(Base):
    """Complaint component category."""
    __tablename__ = "complaint_components"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, nullable=False)  # Increased from 100 to 200
    category = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.now())


class Complaint(Base):
    """NHTSA complaint model."""
    __tablename__ = "complaints"
    
    id = Column(Integer, primary_key=True, index=True)
    nhtsa_id = Column(String(50), unique=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    vin = Column(String(17), index=True)
    make = Column(String(100), index=True)
    model = Column(String(100), index=True)
    model_year = Column(Integer, index=True)
    component = Column(String(200), index=True)
    component_id = Column(Integer, ForeignKey("complaint_components.id"), nullable=True)
    symptom = Column(Text)
    description = Column(Text)
    complaint_date = Column(Date, index=True)
    date_received = Column(Date)
    state = Column(String(50), index=True)
    city = Column(String(100))
    odometer_value = Column(Integer)
    odometer_unit = Column(String(20))
    crashes = Column(Integer, default=0, index=True)
    fires = Column(Integer, default=0, index=True)
    injuries = Column(Integer, default=0, index=True)
    deaths = Column(Integer, default=0)
    description_embedding = Column(Vector(1536))  # OpenAI embedding dimension
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    vehicle = relationship("Vehicle", back_populates="complaints")


class Recall(Base):
    """NHTSA recall model."""
    __tablename__ = "recalls"
    
    id = Column(Integer, primary_key=True, index=True)
    nhtsa_id = Column(String(50), unique=True, index=True)
    recall_number = Column(String(100))
    recall_date = Column(Date, index=True)
    make = Column(String(100), index=True)
    model = Column(String(100), index=True)
    year_start = Column(Integer, index=True)
    year_end = Column(Integer, index=True)
    component = Column(String(200), index=True)
    defect_description = Column(Text)
    consequence_summary = Column(Text)
    remedy_description = Column(Text)
    nhtsa_campaign_number = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())


class ComplaintGeography(Base):
    """Geographic aggregation of complaints."""
    __tablename__ = "complaint_geography"
    
    id = Column(Integer, primary_key=True, index=True)
    make = Column(String(100), index=True)
    model = Column(String(100), index=True)
    model_year = Column(Integer, index=True)
    component = Column(String(200), index=True)
    state = Column(String(50), index=True)
    complaint_count = Column(Integer, default=0)
    crashes = Column(Integer, default=0)
    fires = Column(Integer, default=0)
    injuries = Column(Integer, default=0)
    last_updated = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())


class Conversation(Base):
    """Conversation history storage."""
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String(100), unique=True, nullable=False, index=True)
    messages = Column(JSONB)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
