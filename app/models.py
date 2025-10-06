from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, func, Text
from sqlalchemy.orm import relationship
from .database import Base
import enum

class UserRole(str, enum.Enum):
    """User role enumeration"""
    ADMIN = "admin"  # Full access
    OPERATOR = "operator"  # Can manage cameras and recordings
    VIEWER = "viewer"  # Can only view streams and recordings

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)
    full_name = Column(String, nullable=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    role = Column(String, default="viewer", nullable=False)  # Store as string, validate with UserRole enum
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)

class Camera(Base):
    __tablename__ = "cameras"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    # Store encrypted credentials separately
    camera_host = Column(String, nullable=False)  # IP or hostname
    camera_port = Column(Integer, default=554)  # RTSP port
    camera_username_encrypted = Column(Text, nullable=True)  # Encrypted username
    camera_password_encrypted = Column(Text, nullable=True)  # Encrypted password
    stream_path = Column(String, default="/stream1")  # e.g., /stream1, /live, etc.
    # Keep rtsp_url for backwards compatibility, but it will be generated
    rtsp_url = Column(String, nullable=True)
    resolution = Column(String, default="1920x1080")
    location = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    manufacturer = Column(String, nullable=True)  # Camera brand
    model = Column(String, nullable=True)  # Camera model
    added_on = Column(DateTime(timezone=True), server_default=func.now())
    added_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Relationships
    recordings = relationship("Recording", back_populates="camera")
    owner = relationship("User", foreign_keys=[added_by])

class RecordingType(str, enum.Enum):
    """Recording type enumeration"""
    MANUAL = "manual"  # Manually started recording
    SCHEDULED = "scheduled"  # Scheduled recording
    MOTION = "motion"  # Motion detection triggered
    CONTINUOUS = "continuous"  # Continuous recording

class Recording(Base):
    __tablename__ = "recordings"
    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(Integer, ForeignKey("cameras.id"), nullable=False)
    file_path = Column(String, nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=True)
    duration = Column(Integer, nullable=True)  # Duration in seconds
    size_mb = Column(Float, nullable=True)
    recording_type = Column(String, default="manual")  # Store as string, validate with RecordingType enum
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_archived = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    
    # Relationships
    camera = relationship("Camera", back_populates="recordings")
    creator = relationship("User", foreign_keys=[created_by])

class AuditLog(Base):
    """Audit log for tracking user actions"""
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String, nullable=False)  # e.g., "view_stream", "download_recording", "delete_camera"
    resource_type = Column(String, nullable=False)  # e.g., "camera", "recording", "user"
    resource_id = Column(Integer, nullable=True)  # ID of the affected resource
    details = Column(Text, nullable=True)  # Additional details (JSON string)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    user = relationship("User")
