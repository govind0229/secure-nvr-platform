# Live Streaming Setup Guide

## 🎥 Overview

Your Custom NVR system now includes a **Live Streaming** feature that displays real-time camera feeds from your RTSP-enabled cameras.

## ✨ Features

### Current Implementation:
- ✅ **Live Streaming Tab** - Dedicated interface for viewing all camera streams
- ✅ **Camera Status Indicators** - Real-time live/offline status with animated indicators
- ✅ **Multi-Camera Grid** - View multiple camera feeds simultaneously
- ✅ **Stream Information** - Display camera location, resolution, and RTSP URL
- ✅ **Quick Actions** - Refresh stream or open in VLC Media Player
- ✅ **Responsive Design** - Grid layout adapts to screen size

### How It Works:
1. The frontend loads all active cameras from the database
2. Each camera is displayed in a card with its stream information
3. RTSP URLs are provided for external player integration
4. Status indicators show which cameras are active/offline

## 📺 Viewing Live Streams

### Method 1: Using VLC Media Player (Recommended)

1. **In the Web Interface:**
   - Go to the "🔴 Live Streaming" tab
   - Find the camera you want to watch
   - Click "▶️ Open in VLC" button
   - The RTSP URL will be copied to your clipboard

2. **In VLC Media Player:**
   - Open VLC Media Player
   - Click `Media` → `Open Network Stream...` (or press Ctrl+N)
   - Paste the RTSP URL (e.g., `rtsp://192.168.1.100:554/stream`)
   - Click "Play"

### Method 2: Using ffplay

```bash
ffplay -rtsp_transport tcp "rtsp://192.168.1.100:554/stream"
```

### Method 3: Using OBS Studio

1. Open OBS Studio
2. Add a new `Media Source`
3. Uncheck "Local File"
4. Paste your RTSP URL
5. Click OK

## 🔧 Advanced Setup: Browser-Based Streaming

For browser-based video playback, you'll need to set up a streaming server that converts RTSP to a web-compatible format.

### Option A: Using FFmpeg with HLS

1. **Install FFmpeg:**
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows - Download from https://ffmpeg.org/download.html
```

2. **Create a streaming script** (`stream.sh`):
```bash
#!/bin/bash
# Convert RTSP to HLS for web playback

RTSP_URL="$1"
OUTPUT_DIR="./static/streams"
CAMERA_ID="$2"

mkdir -p $OUTPUT_DIR

ffmpeg -rtsp_transport tcp -i "$RTSP_URL" \
  -c:v copy \
  -c:a aac \
  -f hls \
  -hls_time 2 \
  -hls_list_size 3 \
  -hls_flags delete_segments \
  "$OUTPUT_DIR/camera_${CAMERA_ID}.m3u8"
```

3. **Make it executable:**
```bash
chmod +x stream.sh
```

4. **Run for each camera:**
```bash
./stream.sh "rtsp://192.168.1.100:554/stream" 1
```

5. **Update the frontend** to use HLS.js:
```html
<script src="https://cdn.jsdelivr.net/npm/hls.js@latest"></script>
<script>
if (Hls.isSupported()) {
    var video = document.getElementById('video');
    var hls = new Hls();
    hls.loadSource('/static/streams/camera_1.m3u8');
    hls.attachMedia(video);
}
</script>
```

### Option B: Using MediaMTX (Recommended)

MediaMTX is a modern streaming server that supports RTSP, WebRTC, and HLS.

1. **Install MediaMTX:**
```bash
# Download from https://github.com/bluenviron/mediamtx/releases

# Extract and run
./mediamtx
```

2. **Configure MediaMTX** (`mediamtx.yml`):
```yaml
paths:
  camera1:
    source: rtsp://192.168.1.100:554/stream
    sourceProtocol: rtsp
    sourceOnDemand: yes
```

3. **Access streams:**
- RTSP: `rtsp://localhost:8554/camera1`
- HLS: `http://localhost:8888/camera1/index.m3u8`
- WebRTC: `http://localhost:8889/camera1`

### Option C: Using Node.js with node-rtsp-stream

1. **Install node-rtsp-stream:**
```bash
npm install node-rtsp-stream
```

2. **Create streaming server** (`stream-server.js`):
```javascript
const Stream = require('node-rtsp-stream');

const cameras = [
  {
    name: 'Camera 1',
    rtspUrl: 'rtsp://192.168.1.100:554/stream',
    wsPort: 9001
  },
  {
    name: 'Camera 2',
    rtspUrl: 'rtsp://192.168.1.101:554/stream',
    wsPort: 9002
  }
];

cameras.forEach(camera => {
  new Stream({
    name: camera.name,
    streamUrl: camera.rtspUrl,
    wsPort: camera.wsPort,
    ffmpegOptions: {
      '-stats': '',
      '-r': 30
    }
  });
  console.log(`${camera.name} streaming on ws://localhost:${camera.wsPort}`);
});
```

3. **Run the server:**
```bash
node stream-server.js
```

4. **Update frontend to use JSMpeg:**
```html
<script src="https://cdn.jsdelivr.net/npm/jsmpeg@0.1/jsmpeg.min.js"></script>
<script>
var player = new JSMpeg.Player('ws://localhost:9001', {
  canvas: document.getElementById('videoCanvas')
});
</script>
```

## 🎬 Adding Backend Streaming Endpoints

If you want to add server-side streaming conversion, here's an example endpoint:

```python
from fastapi import Response
from fastapi.responses import StreamingResponse
import subprocess
import asyncio

@app.get("/stream/camera/{camera_id}/video")
async def stream_camera_video(camera_id: int, db: Session = Depends(get_db)):
    camera = crud.get_camera(db, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    def generate():
        # Use FFmpeg to convert RTSP to MJPEG stream
        process = subprocess.Popen([
            'ffmpeg',
            '-rtsp_transport', 'tcp',
            '-i', camera.rtsp_url,
            '-f', 'mjpeg',
            '-q:v', '5',
            '-'
        ], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        
        try:
            while True:
                chunk = process.stdout.read(1024)
                if not chunk:
                    break
                yield chunk
        finally:
            process.kill()
    
    return StreamingResponse(generate(), media_type="multipart/x-mixed-replace; boundary=frame")
```

## 🔐 RTSP Camera Configuration

### Common RTSP URL Formats:

**Generic:**
```
rtsp://username:password@ip_address:port/stream_path
```

**Examples by Brand:**

**Hikvision:**
```
rtsp://admin:password@192.168.1.100:554/Streaming/Channels/101
```

**Dahua:**
```
rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=1&subtype=0
```

**Axis:**
```
rtsp://root:password@192.168.1.100:554/axis-media/media.amp
```

**Amcrest:**
```
rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=1&subtype=1
```

**Reolink:**
```
rtsp://admin:password@192.168.1.100:554/h264Preview_01_main
```

**TP-Link:**
```
rtsp://admin:password@192.168.1.100:554/stream1
```

## 🛠️ Troubleshooting

### Issue: "Camera Offline" or No Stream

**Solution:**
1. Check if camera is powered on and connected to network
2. Verify the RTSP URL is correct
3. Test connectivity: `ping <camera_ip>`
4. Test RTSP stream with VLC
5. Check firewall settings (port 554)

### Issue: "Connection Timeout"

**Solution:**
1. Ensure RTSP port (usually 554) is open
2. Try changing RTSP transport method: `-rtsp_transport tcp`
3. Check camera credentials
4. Verify camera supports RTSP

### Issue: "High Latency"

**Solution:**
1. Use TCP transport: `rtsp_transport tcp`
2. Reduce video quality/resolution in camera settings
3. Check network bandwidth
4. Use local network instead of internet streaming

### Issue: "Browser Won't Play RTSP"

**Solution:**
- Browsers cannot play RTSP directly
- Use one of the conversion methods above (HLS/WebRTC)
- Or use VLC/external player

## 📱 Mobile Access

For mobile streaming:

1. **Use MediaMTX with WebRTC** - Best for mobile browsers
2. **Create a mobile app** with libraries like:
   - iOS: `AVPlayer` with HLS
   - Android: `ExoPlayer` with HLS or RTSP
3. **Use VLC for mobile** - Available on iOS and Android

## ⚡ Performance Tips

1. **Limit Concurrent Streams:**
   - Each stream consumes bandwidth and CPU
   - Recommend max 4-6 simultaneous streams per server

2. **Use Substreams:**
   - Most cameras offer main and sub streams
   - Use substream (lower quality) for live viewing
   - Use mainstream only for recordings

3. **Hardware Acceleration:**
```bash
# Use hardware encoding (if available)
ffmpeg -hwaccel cuda -i rtsp://... # NVIDIA GPU
ffmpeg -hwaccel videotoolbox -i rtsp://... # macOS
```

4. **Optimize Network:**
   - Use wired connections for cameras
   - Dedicated VLAN for camera traffic
   - QoS settings for video priority

## 🔗 Useful Resources

- **FFmpeg Documentation:** https://ffmpeg.org/documentation.html
- **MediaMTX:** https://github.com/bluenviron/mediamtx
- **HLS.js:** https://github.com/video-dev/hls.js
- **JSMpeg:** https://github.com/phoboslab/jsmpeg
- **VLC Media Player:** https://www.videolan.org/vlc/

## 📝 Next Steps

To enable full browser-based streaming:

1. Choose a streaming method (HLS, WebRTC, or WebSocket)
2. Set up the streaming server/converter
3. Update the frontend video players
4. Test with your cameras
5. Optimize for your network conditions

For a quick test, use VLC or ffplay to verify your RTSP streams work correctly before implementing browser-based streaming.
