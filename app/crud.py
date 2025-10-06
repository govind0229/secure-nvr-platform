from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from . import models, schemas
from .auth import get_password_hash, verify_password
from .encryption import encrypt_string, decrypt_string, build_rtsp_url, mask_password
from typing import Optional
from datetime import datetime

# User CRUD
def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, username: str, password: str, email: str = None, full_name: str = None, role: models.UserRole = models.UserRole.VIEWER):
    hashed = get_password_hash(password)
    db_user = models.User(
        username=username, 
        hashed_password=hashed, 
        email=email, 
        full_name=full_name,
        role=role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user_last_login(db: Session, user_id: int):
    """Update user's last login timestamp"""
    user = get_user_by_id(db, user_id)
    if user:
        user.last_login = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user

def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    # Update last login
    update_user_last_login(db, user.id)
    return user

# Camera CRUD with encryption
def create_camera_secure(db: Session, camera_data: schemas.CameraCreateSecure, user_id: int):
    """Create camera with encrypted credentials"""
    # Encrypt credentials
    encrypted_username = encrypt_string(camera_data.camera_username)
    encrypted_password = encrypt_string(camera_data.camera_password)
    
    # Build RTSP URL (for display purposes, will be regenerated when needed)
    rtsp_url = build_rtsp_url(
        camera_data.camera_host,
        camera_data.camera_port,
        camera_data.camera_username,
        camera_data.camera_password,
        camera_data.stream_path
    )
    
    db_camera = models.Camera(
        name=camera_data.name,
        camera_host=camera_data.camera_host,
        camera_port=camera_data.camera_port,
        camera_username_encrypted=encrypted_username,
        camera_password_encrypted=encrypted_password,
        stream_path=camera_data.stream_path,
        rtsp_url=rtsp_url,  # Store for backwards compatibility
        resolution=camera_data.resolution,
        location=camera_data.location,
        manufacturer=camera_data.manufacturer,
        model=camera_data.model,
        is_active=camera_data.is_active,
        added_by=user_id
    )
    db.add(db_camera)
    db.commit()
    db.refresh(db_camera)
    return db_camera

def get_camera_rtsp_url(camera: models.Camera) -> str:
    """Get decrypted RTSP URL for a camera"""
    if camera.rtsp_url and not camera.camera_username_encrypted:
        # Legacy camera with direct RTSP URL
        return camera.rtsp_url
    
    # Decrypt credentials and build URL
    username = decrypt_string(camera.camera_username_encrypted)
    password = decrypt_string(camera.camera_password_encrypted)
    
    return build_rtsp_url(
        camera.camera_host,
        camera.camera_port,
        username,
        password,
        camera.stream_path
    )

def get_cameras(db: Session, skip: int = 0, limit: int = 100, user_role: models.UserRole = None):
    query = db.query(models.Camera)
    # Viewers can only see active cameras
    if user_role == models.UserRole.VIEWER:
        query = query.filter(models.Camera.is_active == True)
    return query.offset(skip).limit(limit).all()

def get_camera(db: Session, camera_id: int):
    return db.query(models.Camera).filter(models.Camera.id == camera_id).first()

def update_camera(db: Session, camera_id: int, camera_update: schemas.CameraUpdate):
    """Update camera settings"""
    camera = get_camera(db, camera_id)
    if not camera:
        return None
    
    update_data = camera_update.model_dump(exclude_unset=True)
    
    # Handle credential updates
    if "camera_username" in update_data:
        camera.camera_username_encrypted = encrypt_string(update_data.pop("camera_username"))
    if "camera_password" in update_data:
        camera.camera_password_encrypted = encrypt_string(update_data.pop("camera_password"))
    
    # Update other fields
    for key, value in update_data.items():
        setattr(camera, key, value)
    
    # Regenerate RTSP URL if credentials or host changed
    if any(k in update_data for k in ["camera_host", "camera_port", "stream_path"]) or \
       camera_update.camera_username or camera_update.camera_password:
        camera.rtsp_url = get_camera_rtsp_url(camera)
    
    db.commit()
    db.refresh(camera)
    return camera

# Legacy camera functions for backwards compatibility
def create_camera(db: Session, name: str, rtsp_url: str, resolution: str = "1920x1080", location: str = None):
    db_camera = models.Camera(
        name=name, 
        rtsp_url=rtsp_url, 
        resolution=resolution, 
        location=location,
        camera_host="legacy",
        camera_port=554,
        stream_path="/stream1"
    )
    db.add(db_camera)
    db.commit()
    db.refresh(db_camera)
    return db_camera

def delete_camera(db: Session, camera_id: int):
    camera = get_camera(db, camera_id)
    if camera:
        db.delete(camera)
        db.commit()
        return True
    return False

# Recording CRUD
def get_recordings(db: Session, skip: int = 0, limit: int = 100, camera_id: int = None, user_role: models.UserRole = None):
    query = db.query(models.Recording)
    if camera_id:
        query = query.filter(models.Recording.camera_id == camera_id)
    # Viewers can't see archived recordings
    if user_role == models.UserRole.VIEWER:
        query = query.filter(models.Recording.is_archived == False)
    return query.order_by(desc(models.Recording.start_time)).offset(skip).limit(limit).all()

def get_recording(db: Session, recording_id: int):
    return db.query(models.Recording).filter(models.Recording.id == recording_id).first()

def create_recording(db: Session, camera_id: int, file_path: str, start_time, end_time=None, duration: int = None, size_mb: float = None, recording_type: models.RecordingType = models.RecordingType.MANUAL, user_id: int = None, notes: str = None):
    db_recording = models.Recording(
        camera_id=camera_id,
        file_path=file_path,
        start_time=start_time,
        end_time=end_time,
        duration=duration,
        size_mb=size_mb,
        recording_type=recording_type,
        created_by=user_id,
        notes=notes
    )
    db.add(db_recording)
    db.commit()
    db.refresh(db_recording)
    return db_recording

def update_recording(db: Session, recording_id: int, recording_update: schemas.RecordingUpdate):
    """Update recording metadata"""
    recording = get_recording(db, recording_id)
    if not recording:
        return None
    
    update_data = recording_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(recording, key, value)
    
    db.commit()
    db.refresh(recording)
    return recording

def delete_recording(db: Session, recording_id: int):
    recording = get_recording(db, recording_id)
    if recording:
        db.delete(recording)
        db.commit()
        return True
    return False

# Audit Log CRUD
def create_audit_log(db: Session, user_id: int, action: str, resource_type: str, resource_id: int = None, details: str = None, ip_address: str = None, user_agent: str = None):
    """Create an audit log entry"""
    log_entry = models.AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry

def get_audit_logs(db: Session, skip: int = 0, limit: int = 100, user_id: int = None, resource_type: str = None):
    """Get audit logs with optional filters"""
    query = db.query(models.AuditLog)
    if user_id:
        query = query.filter(models.AuditLog.user_id == user_id)
    if resource_type:
        query = query.filter(models.AuditLog.resource_type == resource_type)
    return query.order_by(desc(models.AuditLog.timestamp)).offset(skip).limit(limit).all()

# Dashboard Statistics
def get_dashboard_stats(db: Session):
    """Get dashboard statistics"""
    total_cameras = db.query(func.count(models.Camera.id)).scalar()
    active_cameras = db.query(func.count(models.Camera.id)).filter(models.Camera.is_active == True).scalar()
    total_recordings = db.query(func.count(models.Recording.id)).scalar()
    total_storage = db.query(func.sum(models.Recording.size_mb)).scalar() or 0.0
    
    # Get recent activity
    recent_logs = get_audit_logs(db, limit=10)
    
    return {
        "total_cameras": total_cameras,
        "active_cameras": active_cameras,
        "total_recordings": total_recordings,
        "total_storage_mb": total_storage,
        "recent_activities": recent_logs
    }
