from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from app.models import UserRole, RecordingType

class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = UserRole.VIEWER

class UserRead(BaseModel):
    id: int
    username: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: bool
    role: UserRole
    created_at: datetime
    last_login: Optional[datetime] = None
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# New secure camera schemas with separate credentials
class CameraCreateSecure(BaseModel):
    """Create camera with encrypted credentials"""
    name: str
    camera_host: str  # IP or hostname
    camera_port: int = 554
    camera_username: str  # Will be encrypted before storage
    camera_password: str  # Will be encrypted before storage
    stream_path: str = "/stream1"
    resolution: Optional[str] = "1920x1080"
    location: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    is_active: Optional[bool] = True

class CameraUpdate(BaseModel):
    """Update camera settings"""
    name: Optional[str] = None
    camera_host: Optional[str] = None
    camera_port: Optional[int] = None
    camera_username: Optional[str] = None
    camera_password: Optional[str] = None
    stream_path: Optional[str] = None
    resolution: Optional[str] = None
    location: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    is_active: Optional[bool] = None

class CameraRead(BaseModel):
    """Read camera info (without exposing raw credentials)"""
    id: int
    name: str
    camera_host: str
    camera_port: int
    stream_path: str
    resolution: str
    location: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    is_active: bool
    added_on: datetime
    rtsp_url_masked: Optional[str] = None  # RTSP URL with password masked
    class Config:
        from_attributes = True

# Legacy camera schemas for backwards compatibility
class CameraBase(BaseModel):
    name: str
    rtsp_url: str
    resolution: Optional[str] = "1920x1080"
    location: Optional[str] = None
    is_active: Optional[bool] = True

class CameraCreate(CameraBase):
    pass

class RecordingBase(BaseModel):
    camera_id: int
    file_path: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: Optional[int] = None
    size_mb: Optional[float] = None
    recording_type: Optional[RecordingType] = RecordingType.MANUAL
    notes: Optional[str] = None

class RecordingCreate(RecordingBase):
    pass

class RecordingRead(RecordingBase):
    id: int
    is_archived: bool
    created_by: Optional[int] = None
    class Config:
        from_attributes = True

class RecordingUpdate(BaseModel):
    notes: Optional[str] = None
    is_archived: Optional[bool] = None

# Audit Log schemas
class AuditLogCreate(BaseModel):
    action: str
    resource_type: str
    resource_id: Optional[int] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class AuditLogRead(BaseModel):
    id: int
    user_id: int
    action: str
    resource_type: str
    resource_id: Optional[int] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    timestamp: datetime
    class Config:
        from_attributes = True

# Statistics and Dashboard schemas
class DashboardStats(BaseModel):
    total_cameras: int
    active_cameras: int
    total_recordings: int
    total_storage_mb: float
    recent_activities: List[AuditLogRead]
