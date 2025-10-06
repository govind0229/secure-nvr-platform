from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List, Optional
import os
from pathlib import Path
import cv2
import asyncio
from threading import Lock

from . import crud, models, schemas
from .database import engine, Base
from .deps import get_db, get_current_user
from .auth import create_access_token

# create tables if not using migrations (helps quickstart)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Custom NVR Backend")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/")
async def read_root():
    """Serve the frontend HTML"""
    html_file = Path(__file__).parent.parent / "static" / "index.html"
    if html_file.exists():
        with open(html_file, "r") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    return {
        "message": "Custom NVR Backend API",
        "version": "1.0",
        "endpoints": {
            "signup": "/signup (POST)",
            "login": "/token (POST)",
            "user_profile": "/users/me (GET)",
            "docs": "/docs (GET)",
            "redoc": "/redoc (GET)"
        }
    }

@app.post("/signup", response_model=schemas.UserRead)
def signup(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if username already exists
    if crud.get_user_by_username(db, user_in.username):
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Check if email already exists (if email is provided)
    if user_in.email:
        existing_user = db.query(models.User).filter(models.User.email == user_in.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    try:
        user = crud.create_user(db, user_in.username, user_in.password, email=user_in.email, full_name=user_in.full_name)
        return user
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    access_token_expires = timedelta(minutes=60)
    access_token = create_access_token(subject=user.username, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me", response_model=schemas.UserRead)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user

# Camera endpoints
@app.get("/cameras", response_model=List[schemas.CameraRead])
def list_cameras(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    cameras = crud.get_cameras(db, skip=skip, limit=limit)
    return cameras

@app.post("/cameras", response_model=schemas.CameraRead)
def create_camera(camera: schemas.CameraCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.create_camera(db, camera.name, camera.rtsp_url, camera.resolution, camera.location)

@app.delete("/cameras/{camera_id}")
def delete_camera(camera_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if crud.delete_camera(db, camera_id):
        return {"message": "Camera deleted successfully"}
    raise HTTPException(status_code=404, detail="Camera not found")

# Recording endpoints
@app.get("/recordings", response_model=List[schemas.RecordingRead])
def list_recordings(skip: int = 0, limit: int = 100, camera_id: Optional[int] = None, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    recordings = crud.get_recordings(db, skip=skip, limit=limit, camera_id=camera_id)
    return recordings

@app.post("/recordings", response_model=schemas.RecordingRead)
def create_recording(recording: schemas.RecordingCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.create_recording(
        db, 
        recording.camera_id, 
        recording.file_path, 
        recording.start_time, 
        recording.end_time, 
        recording.duration, 
        recording.size_mb
    )

@app.delete("/recordings/{recording_id}")
def delete_recording(recording_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    recording = crud.get_recording(db, recording_id)
    if not recording:
        raise HTTPException(status_code=404, detail="Recording not found")
    
    # Delete file from filesystem if it exists
    if os.path.exists(recording.file_path):
        try:
            os.remove(recording.file_path)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")
    
    # Delete from database
    if crud.delete_recording(db, recording_id):
        return {"message": "Recording deleted successfully"}
    raise HTTPException(status_code=500, detail="Failed to delete recording from database")

@app.get("/recordings/{recording_id}/download")
def download_recording(recording_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    recording = crud.get_recording(db, recording_id)
    if not recording:
        raise HTTPException(status_code=404, detail="Recording not found")
    
    if not os.path.exists(recording.file_path):
        raise HTTPException(status_code=404, detail="Recording file not found on disk")
    
    filename = os.path.basename(recording.file_path)
    return FileResponse(recording.file_path, media_type="video/mp4", filename=filename)

# Live Streaming endpoints
@app.get("/cameras/{camera_id}/stream")
def get_camera_stream_url(camera_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Get the streaming URL for a camera"""
    camera = crud.get_camera(db, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    return {
        "camera_id": camera.id,
        "camera_name": camera.name,
        "rtsp_url": camera.rtsp_url,
        "stream_url": f"/stream/camera/{camera_id}",
        "is_active": camera.is_active
    }

@app.post("/cameras/{camera_id}/test-connection")
async def test_camera_connection(camera_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Test if a camera RTSP URL is accessible"""
    camera = crud.get_camera(db, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    if not camera.rtsp_url:
        return {"success": False, "message": "No RTSP URL configured"}
    
    try:
        # Try to connect with a short timeout
        cap = cv2.VideoCapture(camera.rtsp_url, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
        cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000)
        
        if not cap.isOpened():
            cap.release()
            return {
                "success": False, 
                "message": "Failed to connect to camera. Check RTSP URL, credentials, and network connectivity.",
                "rtsp_url": camera.rtsp_url
            }
        
        # Try to read one frame
        success, frame = cap.read()
        cap.release()
        
        if success:
            return {
                "success": True, 
                "message": "Camera is accessible and streaming",
                "frame_shape": frame.shape if frame is not None else None
            }
        else:
            return {
                "success": False,
                "message": "Connected to camera but failed to read frames. Camera may be offline or URL may be incorrect.",
                "rtsp_url": camera.rtsp_url
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"Error testing connection: {str(e)}",
            "rtsp_url": camera.rtsp_url
        }

@app.get("/stream/status")
def get_streaming_status(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Get status of all camera streams"""
    cameras = crud.get_cameras(db)
    status = []
    for camera in cameras:
        status.append({
            "camera_id": camera.id,
            "camera_name": camera.name,
            "is_active": camera.is_active,
            "rtsp_url": camera.rtsp_url,
            "resolution": camera.resolution,
            "location": camera.location
        })
    return {"cameras": status, "total": len(cameras)}

# Camera stream cache to avoid reopening streams constantly
camera_streams = {}
stream_locks = {}

def generate_frames(camera_id: int, rtsp_url: str):
    """Generate video frames from RTSP stream with improved error handling"""
    cap = None
    retry_count = 0
    max_retries = 3
    
    try:
        while retry_count < max_retries:
            try:
                # Create new capture with optimized settings
                cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
                
                # Set timeout and buffer properties for better performance
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize latency
                cap.set(cv2.CAP_PROP_FPS, 15)  # Limit to 15 FPS to reduce bandwidth
                
                # Set timeout (in milliseconds) - 10 seconds
                cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000)
                cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 10000)
                
                if not cap.isOpened():
                    print(f"Camera {camera_id}: Failed to open RTSP stream: {rtsp_url}")
                    retry_count += 1
                    if cap:
                        cap.release()
                    asyncio.sleep(2)  # Wait before retry
                    continue
                
                print(f"Camera {camera_id}: Successfully connected to RTSP stream")
                break
                
            except Exception as e:
                print(f"Camera {camera_id}: Error connecting to stream (attempt {retry_count + 1}/{max_retries}): {str(e)}")
                retry_count += 1
                if cap:
                    cap.release()
                if retry_count < max_retries:
                    asyncio.sleep(2)
        
        if not cap or not cap.isOpened():
            # Send error frame
            error_msg = f"Failed to connect to camera {camera_id}. Check RTSP URL and network connectivity."
            print(error_msg)
            yield b''
            return
        
        consecutive_failures = 0
        max_consecutive_failures = 30  # Allow 30 failed reads before giving up
        
        while True:
            success, frame = cap.read()
            
            if not success:
                consecutive_failures += 1
                print(f"Camera {camera_id}: Failed to read frame (attempt {consecutive_failures}/{max_consecutive_failures})")
                
                if consecutive_failures >= max_consecutive_failures:
                    print(f"Camera {camera_id}: Too many consecutive failures, stopping stream")
                    break
                
                # Try to reconnect every 10 failures
                if consecutive_failures % 10 == 0:
                    print(f"Camera {camera_id}: Attempting to reconnect...")
                    cap.release()
                    cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000)
                    cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 10000)
                
                continue
            
            # Reset failure counter on successful read
            consecutive_failures = 0
            
            # Encode frame as JPEG with compression
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
            if not ret:
                continue
            
            frame_bytes = buffer.tobytes()
            
            # Yield frame in multipart format
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
    except GeneratorExit:
        print(f"Camera {camera_id}: Client disconnected from stream")
    except Exception as e:
        print(f"Camera {camera_id}: Unexpected error in stream: {str(e)}")
    finally:
        if cap:
            cap.release()
            print(f"Camera {camera_id}: Released video capture")

@app.get("/stream/camera/{camera_id}")
async def stream_camera(camera_id: int, token: str, db: Session = Depends(get_db)):
    """Stream live video from camera - uses query parameter for auth since img tags can't set headers"""
    # Authenticate using token from query parameter
    from .auth import decode_access_token
    
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    
    user = crud.get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Get camera and validate
    camera = crud.get_camera(db, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    if not camera.is_active:
        raise HTTPException(status_code=400, detail="Camera is not active")
    
    if not camera.rtsp_url:
        raise HTTPException(status_code=400, detail="Camera has no RTSP URL configured")
    
    return StreamingResponse(
        generate_frames(camera_id, camera.rtsp_url),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )
