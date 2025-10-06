# Troubleshooting Guide - Live Camera Streaming

## Common Issues and Solutions

### 1. "Stream timeout triggered" or "Couldn't read video stream"

**Problem:** OpenCV cannot connect to your RTSP camera stream.

**Common Causes:**
- Incorrect RTSP URL format
- Wrong camera credentials
- Camera is offline or not accessible
- Network firewall blocking RTSP port (usually 554)
- Camera doesn't support RTSP
- Typo in stream path (e.g., "steam1" instead of "stream1")

**Solutions:**

#### Check Your RTSP URL Format
Common RTSP URL formats for different camera brands:

```
# Generic format
rtsp://username:password@camera_ip:port/stream_path

# Hikvision
rtsp://admin:password@192.168.1.64:554/Streaming/Channels/101

# Dahua
rtsp://admin:password@192.168.1.108:554/cam/realmonitor?channel=1&subtype=0

# Axis
rtsp://root:password@192.168.1.100/axis-media/media.amp

# Foscam
rtsp://username:password@192.168.1.110:554/videoMain

# Amcrest
rtsp://admin:password@192.168.1.120:554/cam/realmonitor?channel=1&subtype=1

# Generic IP Camera
rtsp://admin:password@192.168.1.130:554/stream1
rtsp://admin:password@192.168.1.130:554/live/ch00_0
```

#### Verify Camera Connectivity

1. **Ping the camera:**
   ```bash
   ping 192.168.1.64
   ```

2. **Test with VLC Media Player:**
   - Open VLC
   - Go to Media → Open Network Stream
   - Paste your RTSP URL
   - Click Play
   
   If VLC can't play it, the backend won't be able to either.

3. **Test with FFmpeg:**
   ```bash
   ffmpeg -rtsp_transport tcp -i "rtsp://username:password@camera_ip:554/stream" -frames:v 1 test.jpg
   ```

4. **Check firewall rules:**
   - RTSP typically uses port 554
   - Make sure your firewall allows outbound connections to this port

#### Fix Common URL Issues

1. **URL Encoding for Special Characters:**
   If your password contains special characters like `@`, `#`, `:`, encode them:
   - `@` → `%40`
   - `#` → `%23`
   - `:` → `%3A`
   
   Example: `rtsp://admin:P@ssw0rd@192.168.1.64:554/stream`
   Should be: `rtsp://admin:P%40ssw0rd@192.168.1.64:554/stream`

2. **Try different stream paths:**
   - `/stream1` or `/stream2`
   - `/live` or `/live/ch00_0`
   - `/h264` or `/h264_stream`
   - Consult your camera's manual for the correct path

3. **Try TCP instead of UDP:**
   Some cameras work better with TCP transport. Modify the URL:
   ```
   rtsp://username:password@camera_ip:554/stream?tcp
   ```

### 2. Stream Loads Very Slowly

**Solutions:**
- Check your network bandwidth
- Reduce camera resolution in camera settings
- Use a wired connection instead of WiFi
- Make sure the camera and server are on the same subnet

### 3. "Camera is not active" Error

**Solution:**
Edit the camera in the Cameras tab and make sure the "Active" checkbox is enabled.

### 4. Browser Shows Loading Spinner Forever

**Possible causes:**
1. Backend can't connect to camera (check server logs)
2. RTSP URL is incorrect
3. Camera requires authentication that wasn't provided

**Steps to diagnose:**
1. Check browser console (F12) for error messages
2. Check backend server logs for OpenCV errors
3. Use the "Test Connection" button (if implemented) to verify connectivity
4. Try opening the RTSP URL in VLC first to confirm it works

### 5. "401 Unauthorized" When Accessing Stream

**Solution:**
- Clear your browser cache and cookies
- Log out and log back in
- Check that your authentication token hasn't expired

## Testing Your Camera

### Step 1: Test with VLC (Recommended)
Before adding a camera to the NVR system, always test with VLC first:

1. Open VLC Media Player
2. Media → Open Network Stream
3. Enter your RTSP URL: `rtsp://username:password@camera_ip:554/stream_path`
4. Click "Show more options"
5. Set caching to 1000ms
6. Click Play

If VLC works, the URL is correct!

### Step 2: Test with FFmpeg
```bash
# Test connection and grab a frame
ffmpeg -rtsp_transport tcp -i "rtsp://user:pass@192.168.1.64:554/stream" -frames:v 1 test.jpg

# Test with timeout
ffmpeg -timeout 5000000 -rtsp_transport tcp -i "rtsp://user:pass@192.168.1.64:554/stream" -t 5 test.mp4
```

### Step 3: Use curl to test HTTP endpoints
```bash
# Test if camera web interface is accessible
curl -v http://192.168.1.64

# Test with authentication
curl -u username:password http://192.168.1.64
```

## Finding Your Camera's RTSP URL

### Method 1: Check Camera Documentation
Look for:
- "RTSP URL"
- "Streaming URL"
- "Network Video Stream"
- "Third-party Integration"

### Method 2: Use Camera Discovery Tools
- ONVIF Device Manager (Windows)
- IP Camera Viewer (Mac/Windows)
- Angry IP Scanner (to find camera IP)

### Method 3: Check Camera Web Interface
1. Open camera web interface in browser: `http://camera_ip`
2. Log in with camera credentials
3. Look for Network/Streaming/RTSP settings
4. Copy the RTSP URL shown

### Method 4: Use ONVIF Protocol
Many cameras support ONVIF which provides standardized RTSP URLs:
```python
# Example ONVIF discovery script
from onvif import ONVIFCamera
camera = ONVIFCamera('192.168.1.64', 80, 'admin', 'password')
media_service = camera.create_media_service()
profiles = media_service.GetProfiles()
print(media_service.GetStreamUri({'ProfileToken': profiles[0].token}))
```

## Server-Side Optimization

### Reduce CPU Usage
If streaming is using too much CPU:

1. **Lower the frame rate** - Edit `app/main.py`:
   ```python
   cap.set(cv2.CAP_PROP_FPS, 10)  # Reduce from 15 to 10 FPS
   ```

2. **Reduce JPEG quality** - Edit `app/main.py`:
   ```python
   cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])  # Reduce from 70 to 50
   ```

3. **Resize frames** - Add before encoding:
   ```python
   frame = cv2.resize(frame, (640, 480))  # Resize to smaller resolution
   ```

### Improve Latency
For lower latency:

1. Set buffer size to 1 (already done)
2. Use TCP transport for more reliable connections
3. Ensure camera and server are on same subnet
4. Use wired connections instead of WiFi

## Getting More Help

### Check Server Logs
```bash
# View real-time logs
tail -f /path/to/logs

# Or check terminal where uvicorn is running
```

### Enable Debug Mode
Add to your camera RTSP URL for more verbose logging:
```
rtsp://user:pass@ip:554/stream?debug=1
```

### Camera Vendor Support
Contact your camera manufacturer with:
- Camera model number
- Firmware version
- Current network configuration
- What you're trying to accomplish

## Still Having Issues?

1. **Verify camera basics:**
   - Can you access camera web interface?
   - Can you view stream in camera's own app?
   - Is camera on same network as server?

2. **Check network:**
   - Ping camera IP
   - Run traceroute to camera
   - Check firewall rules
   - Verify RTSP port 554 is not blocked

3. **Try a different camera:**
   - Test with a different camera model
   - Try a USB webcam for testing
   - Use a public RTSP test stream

4. **Update software:**
   - Update camera firmware
   - Update OpenCV: `pip install --upgrade opencv-python-headless`
   - Update backend dependencies: `pip install --upgrade -r requirements.txt`

## Example: Complete Camera Setup

Here's a working example from start to finish:

```bash
# 1. Find your camera IP (example: 192.168.1.64)
ping 192.168.1.64

# 2. Access camera web interface
# Open browser: http://192.168.1.64
# Login with credentials

# 3. Find RTSP URL in camera settings
# Example found: rtsp://192.168.1.64:554/Streaming/Channels/101

# 4. Test with VLC
# Open VLC → Media → Open Network Stream
# URL: rtsp://admin:MyPassword@192.168.1.64:554/Streaming/Channels/101

# 5. If VLC works, add to NVR system:
# - Go to Cameras tab
# - Click "Add Camera"
# - Name: "Front Door"
# - RTSP URL: rtsp://admin:MyPassword@192.168.1.64:554/Streaming/Channels/101
# - Resolution: 1920x1080
# - Location: "Front Entrance"
# - Check "Active"
# - Click "Add Camera"

# 6. View in Live Streaming tab
# Stream should start playing automatically
```

## Quick Reference: Common Error Messages

| Error Message | Likely Cause | Solution |
|--------------|--------------|----------|
| "Stream timeout triggered" | Can't connect to camera | Check IP, port, credentials |
| "Couldn't read video stream" | Invalid RTSP URL | Verify URL format and path |
| "Camera is not active" | Camera disabled in settings | Enable camera in Cameras tab |
| "401 Unauthorized" | Authentication failed | Check username/password |
| "Failed to read frames" | Camera offline | Check camera power and network |
| "Connection refused" | Wrong port or firewall | Verify port 554 is open |

---

**Need more help?** Check the main README.md and STREAMING_GUIDE.md files for additional information.
