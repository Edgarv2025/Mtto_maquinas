from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Enum
from sqlalchemy.orm import relationship
import enum
from datetime import datetime
from .database import Base

class RoleEnum(enum.Enum):
    ADMIN = "admin"
    JEFE = "jefe"
    OPERARIO = "operario"

class MaintenanceType(enum.Enum):
    PREVENTIVO = "preventivo"
    CORRECTIVO = "correctivo"

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    role = Column(Enum(RoleEnum), nullable=False)

class Machine(Base):
    __tablename__ = 'machines'
    id = Column(Integer, primary_key=True, index=True)
    internal_id = Column(String(50), unique=True, index=True, nullable=False)  # ID de máquina interno
    description = Column(String(200), nullable=False)
    reference = Column(String(100))
    brand = Column(String(100))
    location = Column(String(100))
    accumulated_hours = Column(Float, default=0.0)

    images = relationship("MachineImage", back_populates="machine", cascade="all, delete-orphan")
    activities = relationship("Activity", back_populates="machine", cascade="all, delete-orphan")
    maintenance_records = relationship("MaintenanceRecord", back_populates="machine", cascade="all, delete-orphan")

class MachineImage(Base):
    __tablename__ = 'machine_images'
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey('machines.id'), nullable=False)
    image_path = Column(String(500), nullable=False)

    machine = relationship("Machine", back_populates="images")

class Activity(Base):
    __tablename__ = 'activities'
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey('machines.id'), nullable=False)
    description = Column(String(200), nullable=False)
    frequency_hours = Column(Float, nullable=False)  # Cada cuántas horas se debe hacer

    machine = relationship("Machine", back_populates="activities")

class ServiceOrder(Base):
    __tablename__ = 'service_orders'
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey('machines.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class MaintenanceRecord(Base):
    __tablename__ = 'maintenance_records'
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey('machines.id'), nullable=False)
    type = Column(Enum(MaintenanceType), nullable=False)
    order_number = Column(String(50), nullable=True) # Consecutivo de orden
    user_id_created = Column(Integer, ForeignKey('users.id'))  # Quien registró el mantenimiento
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    observations = Column(Text)

    machine = relationship("Machine", back_populates="maintenance_records")
    user_creator = relationship("User", foreign_keys=[user_id_created])
    activities_done = relationship("MaintenanceActivityLog", back_populates="record", cascade="all, delete-orphan")
    materials = relationship("MaintenanceMaterial", back_populates="record", cascade="all, delete-orphan")

class MaintenanceActivityLog(Base):
    __tablename__ = 'maintenance_activity_logs'
    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, ForeignKey('maintenance_records.id'), nullable=False)
    description = Column(String(200), nullable=False) # Copia de la actividad o nueva si es correctivo
    user_id_executed = Column(Integer, ForeignKey('users.id')) # Operario que lo hizo
    time_taken_minutes = Column(Integer)

    record = relationship("MaintenanceRecord", back_populates="activities_done")
    user_executor = relationship("User")

class MaintenanceMaterial(Base):
    __tablename__ = 'maintenance_materials'
    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, ForeignKey('maintenance_records.id'), nullable=False)
    description = Column(String(200), nullable=False)
    quantity = Column(Float, nullable=False)

    record = relationship("MaintenanceRecord", back_populates="materials")
