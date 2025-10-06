// API Configuration
const API_URL = 'http://localhost:8000';
let authToken = localStorage.getItem('authToken');
let currentUser = null;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    if (authToken) {
        checkAuth();
    }
});

// Auth Tab Switching
function switchAuthTab(tab) {
    document.querySelectorAll('#authCard .tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('#authCard .tab-content').forEach(c => c.classList.remove('active'));
    
    if (tab === 'login') {
        document.querySelectorAll('#authCard .tab')[0].classList.add('active');
        document.getElementById('loginForm').classList.add('active');
    } else {
        document.querySelectorAll('#authCard .tab')[1].classList.add('active');
        document.getElementById('signupForm').classList.add('active');
    }
    clearAlert('alertContainer');
}

// Dashboard Tab Switching
function switchDashboardTab(tab) {
    document.querySelectorAll('#dashboardCard .tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('#dashboardCard .tab-content').forEach(c => c.classList.remove('active'));
    
    if (tab === 'liveStreaming') {
        document.querySelectorAll('#dashboardCard .tab')[0].classList.add('active');
        document.getElementById('liveStreamingTab').classList.add('active');
        loadLiveStreams();
    } else if (tab === 'recordings') {
        document.querySelectorAll('#dashboardCard .tab')[1].classList.add('active');
        document.getElementById('recordingsTab').classList.add('active');
        loadRecordings();
        loadCamerasForDropdown();
    } else if (tab === 'cameras') {
        document.querySelectorAll('#dashboardCard .tab')[2].classList.add('active');
        document.getElementById('camerasTab').classList.add('active');
        loadCameras();
    }
}

// Alert Functions
function showAlert(message, type, container = 'alertContainer') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    
    const alertContainer = document.getElementById(container);
    alertContainer.innerHTML = '';
    alertContainer.appendChild(alertDiv);
    
    setTimeout(() => alertDiv.remove(), 5000);
}

function clearAlert(container) {
    document.getElementById(container).innerHTML = '';
}

// Login Handler
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);
        
        const response = await fetch(`${API_URL}/token`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Login failed');
        }
        
        const data = await response.json();
        authToken = data.access_token;
        localStorage.setItem('authToken', authToken);
        
        await checkAuth();
        showAlert('Login successful!', 'success', 'dashboardAlertContainer');
    } catch (error) {
        showAlert(error.message, 'error');
    }
}

// Signup Handler
async function handleSignup(event) {
    event.preventDefault();
    
    const username = document.getElementById('signupUsername').value;
    const email = document.getElementById('signupEmail').value;
    const fullName = document.getElementById('signupFullName').value;
    const password = document.getElementById('signupPassword').value;
    
    try {
        const response = await fetch(`${API_URL}/signup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username,
                email: email || null,
                full_name: fullName || null,
                password
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Signup failed');
        }
        
        showAlert('Account created successfully! Please login.', 'success');
        switchAuthTab('login');
        
        // Pre-fill login form
        document.getElementById('loginUsername').value = username;
    } catch (error) {
        showAlert(error.message, 'error');
    }
}

// Check Authentication
async function checkAuth() {
    try {
        const response = await fetch(`${API_URL}/users/me`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error('Authentication failed');
        }
        
        currentUser = await response.json();
        document.getElementById('currentUsername').textContent = currentUser.username;
        
        // Show dashboard, hide auth
        document.getElementById('authCard').classList.add('hidden');
        document.getElementById('dashboardCard').classList.remove('hidden');
        
        // Load initial data - Start with Live Streaming tab
        loadLiveStreams();
        loadCamerasForDropdown();
    } catch (error) {
        handleLogout();
    }
}

// Logout Handler
function handleLogout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('authToken');
    
    document.getElementById('authCard').classList.remove('hidden');
    document.getElementById('dashboardCard').classList.add('hidden');
    
    // Clear forms
    document.getElementById('loginUsername').value = '';
    document.getElementById('loginPassword').value = '';
}

// Load Recordings
async function loadRecordings() {
    const container = document.getElementById('recordingsContainer');
    container.innerHTML = '<div class="loading"><div class="spinner"></div><p>Loading recordings...</p></div>';
    
    try {
        const response = await fetch(`${API_URL}/recordings`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) throw new Error('Failed to load recordings');
        
        const recordings = await response.json();
        
        if (recordings.length === 0) {
            container.innerHTML = '<div class="empty-state"><div style="font-size: 48px;">📹</div><h3>No recordings yet</h3><p>Add your first recording to get started</p></div>';
            return;
        }
        
        container.innerHTML = '<div class="recordings-grid"></div>';
        const grid = container.querySelector('.recordings-grid');
        
        recordings.forEach(recording => {
            const card = createRecordingCard(recording);
            grid.appendChild(card);
        });
    } catch (error) {
        container.innerHTML = `<div class="alert alert-error">${error.message}</div>`;
    }
}

// Create Recording Card
function createRecordingCard(recording) {
    const card = document.createElement('div');
    card.className = 'recording-card';
    
    const startTime = new Date(recording.start_time).toLocaleString();
    const endTime = recording.end_time ? new Date(recording.end_time).toLocaleString() : 'Ongoing';
    
    card.innerHTML = `
        <h3>Recording #${recording.id}</h3>
        <div class="recording-info">📹 Camera ID: ${recording.camera_id}</div>
        <div class="recording-info">⏰ Start: ${startTime}</div>
        <div class="recording-info">⏱️ End: ${endTime}</div>
        <div class="recording-info">⏲️ Duration: ${recording.duration || 'N/A'}s</div>
        <div class="recording-info">💾 Size: ${recording.size_mb || 'N/A'} MB</div>
        <div class="recording-info">📁 ${recording.file_path}</div>
        <div class="recording-actions">
            <button class="btn btn-success btn-sm" onclick="downloadRecording(${recording.id})">Download</button>
            <button class="btn btn-danger btn-sm" onclick="deleteRecording(${recording.id})">Delete</button>
        </div>
    `;
    
    return card;
}

// Download Recording
async function downloadRecording(recordingId) {
    try {
        const response = await fetch(`${API_URL}/recordings/${recordingId}/download`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Download failed');
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `recording_${recordingId}.mp4`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        a.remove();
        
        showAlert('Download started!', 'success', 'dashboardAlertContainer');
    } catch (error) {
        showAlert(error.message, 'error', 'dashboardAlertContainer');
    }
}

// Delete Recording
async function deleteRecording(recordingId) {
    if (!confirm('Are you sure you want to delete this recording?')) return;
    
    try {
        const response = await fetch(`${API_URL}/recordings/${recordingId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Delete failed');
        }
        
        showAlert('Recording deleted successfully!', 'success', 'dashboardAlertContainer');
        loadRecordings();
    } catch (error) {
        showAlert(error.message, 'error', 'dashboardAlertContainer');
    }
}

// Show/Hide Add Recording Form
function showAddRecordingForm() {
    document.getElementById('addRecordingForm').classList.remove('hidden');
}

function hideAddRecordingForm() {
    document.getElementById('addRecordingForm').classList.add('hidden');
    document.querySelector('#addRecordingForm form').reset();
}

// Handle Add Recording
async function handleAddRecording(event) {
    event.preventDefault();
    
    const cameraId = parseInt(document.getElementById('recordingCameraId').value);
    const filePath = document.getElementById('recordingFilePath').value;
    const startTime = document.getElementById('recordingStartTime').value;
    const endTime = document.getElementById('recordingEndTime').value;
    const duration = parseInt(document.getElementById('recordingDuration').value) || null;
    const sizeMb = parseFloat(document.getElementById('recordingSizeMb').value) || null;
    
    try {
        const response = await fetch(`${API_URL}/recordings`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                camera_id: cameraId,
                file_path: filePath,
                start_time: startTime,
                end_time: endTime || null,
                duration: duration,
                size_mb: sizeMb
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to add recording');
        }
        
        showAlert('Recording added successfully!', 'success', 'dashboardAlertContainer');
        hideAddRecordingForm();
        loadRecordings();
    } catch (error) {
        showAlert(error.message, 'error', 'dashboardAlertContainer');
    }
}

// Load Cameras
async function loadCameras() {
    const container = document.getElementById('camerasContainer');
    container.innerHTML = '<div class="loading"><div class="spinner"></div><p>Loading cameras...</p></div>';
    
    try {
        const response = await fetch(`${API_URL}/cameras`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) throw new Error('Failed to load cameras');
        
        const cameras = await response.json();
        
        if (cameras.length === 0) {
            container.innerHTML = '<div class="empty-state"><div style="font-size: 48px;">📷</div><h3>No cameras yet</h3><p>Add your first camera to get started</p></div>';
            return;
        }
        
        container.innerHTML = '<div class="cameras-list"></div>';
        const list = container.querySelector('.cameras-list');
        
        cameras.forEach(camera => {
            const item = createCameraItem(camera);
            list.appendChild(item);
        });
    } catch (error) {
        container.innerHTML = `<div class="alert alert-error">${error.message}</div>`;
    }
}

// Create Camera Item
function createCameraItem(camera) {
    const item = document.createElement('div');
    item.className = 'camera-item';
    
    const statusBadge = camera.is_active ? 
        '<span class="badge badge-active">Active</span>' : 
        '<span class="badge badge-inactive">Inactive</span>';
    
    item.innerHTML = `
        <div class="camera-info">
            <h4>${camera.name} ${statusBadge}</h4>
            <p>📍 ${camera.location || 'No location'} | 🎥 ${camera.resolution}</p>
            <p style="font-size: 12px; color: #999;">${camera.rtsp_url}</p>
        </div>
        <div>
            <button class="btn btn-danger btn-sm" onclick="deleteCamera(${camera.id})">Delete</button>
        </div>
    `;
    
    return item;
}

// Delete Camera
async function deleteCamera(cameraId) {
    if (!confirm('Are you sure you want to delete this camera? This will not delete associated recordings.')) return;
    
    try {
        const response = await fetch(`${API_URL}/cameras/${cameraId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Delete failed');
        }
        
        showAlert('Camera deleted successfully!', 'success', 'dashboardAlertContainer');
        loadCameras();
        loadCamerasForDropdown();
    } catch (error) {
        showAlert(error.message, 'error', 'dashboardAlertContainer');
    }
}

// Show/Hide Add Camera Form
function showAddCameraForm() {
    document.getElementById('addCameraForm').classList.remove('hidden');
}

function hideAddCameraForm() {
    document.getElementById('addCameraForm').classList.add('hidden');
    document.querySelector('#addCameraForm form').reset();
}

// Handle Add Camera
async function handleAddCamera(event) {
    event.preventDefault();
    
    const name = document.getElementById('cameraName').value;
    const rtspUrl = document.getElementById('cameraRtspUrl').value;
    const resolution = document.getElementById('cameraResolution').value;
    const location = document.getElementById('cameraLocation').value;
    
    try {
        const response = await fetch(`${API_URL}/cameras`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name,
                rtsp_url: rtspUrl,
                resolution,
                location: location || null,
                is_active: true
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to add camera');
        }
        
        showAlert('Camera added successfully!', 'success', 'dashboardAlertContainer');
        hideAddCameraForm();
        loadCameras();
        loadCamerasForDropdown();
    } catch (error) {
        showAlert(error.message, 'error', 'dashboardAlertContainer');
    }
}

// Load Cameras for Dropdown
async function loadCamerasForDropdown() {
    try {
        const response = await fetch(`${API_URL}/cameras`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) return;
        
        const cameras = await response.json();
        const select = document.getElementById('recordingCameraId');
        
        // Clear existing options except the first one
        select.innerHTML = '<option value="">Select a camera</option>';
        
        cameras.forEach(camera => {
            const option = document.createElement('option');
            option.value = camera.id;
            option.textContent = `${camera.name} (${camera.location || 'No location'})`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Failed to load cameras for dropdown:', error);
    }
}

// Live Streaming Functions
async function loadLiveStreams() {
    const container = document.getElementById('liveStreamsContainer');
    container.innerHTML = '<div class="loading"><div class="spinner"></div><p>Loading live streams...</p></div>';
    
    try {
        const response = await fetch(`${API_URL}/stream/status`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) throw new Error('Failed to load streams');
        
        const data = await response.json();
        const cameras = data.cameras;
        
        if (cameras.length === 0) {
            container.innerHTML = `
                <div class="no-cameras-message">
                    <h3>No Cameras Available</h3>
                    <p>Add cameras in the Cameras tab to see live streams here.</p>
                    <button class="btn btn-primary" onclick="switchDashboardTab('cameras')" style="margin-top: 20px;">
                        Go to Cameras
                    </button>
                </div>
            `;
            return;
        }
        
        container.innerHTML = '<div class="streams-grid"></div>';
        const grid = container.querySelector('.streams-grid');
        
        cameras.forEach(camera => {
            const streamCard = createStreamCard(camera);
            grid.appendChild(streamCard);
        });
    } catch (error) {
        container.innerHTML = `<div class="alert alert-error">${error.message}</div>`;
    }
}

function createStreamCard(camera) {
    const card = document.createElement('div');
    card.className = 'stream-card';
    card.id = `stream-card-${camera.camera_id}`;
    
    const statusClass = camera.is_active ? 'live' : 'offline';
    const statusText = camera.is_active ? 'LIVE' : 'OFFLINE';
    
    // Generate the streaming URL with auth token
    const streamUrl = `${API_URL}/stream/camera/${camera.camera_id}?token=${authToken}`;
    
    card.innerHTML = `
        <div class="stream-header">
            <h3>${camera.camera_name}</h3>
            <div class="stream-status">
                <div class="status-indicator ${statusClass}"></div>
                <span style="font-size: 12px; font-weight: bold;">${statusText}</span>
            </div>
        </div>
        <div class="video-container">
            ${camera.is_active ? 
                `<img class="video-player" id="video-${camera.camera_id}" 
                      src="${streamUrl}" 
                      alt="Loading camera stream..."
                      onerror="handleStreamError(${camera.camera_id})"
                      onload="handleStreamLoad(${camera.camera_id})"
                      style="width: 100%; height: 100%; object-fit: cover;">
                 <div class="stream-loading" id="loading-${camera.camera_id}">
                    <div class="spinner"></div>
                    <p>Connecting to camera...</p>
                    <small style="color: #666;">This may take a few moments</small>
                 </div>` :
                `<div class="stream-placeholder">
                    <div style="font-size: 48px;">📹</div>
                    <p>Camera Offline</p>
                    <small style="display: block; margin-top: 10px; color: #666;">
                        This camera is currently inactive
                    </small>
                </div>`
            }
        </div>
        <div class="stream-info">
            <div class="stream-info-row">
                <span class="stream-info-label">📍 Location:</span>
                <span>${camera.location || 'Not specified'}</span>
            </div>
            <div class="stream-info-row">
                <span class="stream-info-label">🎥 Resolution:</span>
                <span>${camera.resolution}</span>
            </div>
            <div class="stream-info-row">
                <span class="stream-info-label">🔗 RTSP URL:</span>
                <span style="font-size: 11px; word-break: break-all;">${camera.rtsp_url}</span>
            </div>
        </div>
        <div class="stream-controls">
            ${camera.is_active ? `
                <button class="btn btn-success btn-sm" onclick="refreshStream(${camera.camera_id})" title="Refresh Stream">
                    🔄 Refresh
                </button>
                <button class="btn btn-primary btn-sm" onclick="openRTSPInVLC(${camera.camera_id}, '${camera.rtsp_url}')" title="Open in VLC">
                    ▶️ Open in VLC
                </button>
            ` : `
                <button class="btn btn-danger btn-sm" disabled>
                    ⚠️ Camera Offline
                </button>
            `}
        </div>
    `;
    
    return card;
}

function handleStreamLoad(cameraId) {
    const loadingDiv = document.getElementById(`loading-${cameraId}`);
    if (loadingDiv) {
        loadingDiv.style.display = 'none';
    }
}

function handleStreamError(cameraId) {
    const loadingDiv = document.getElementById(`loading-${cameraId}`);
    const videoImg = document.getElementById(`video-${cameraId}`);
    
    if (loadingDiv) {
        loadingDiv.innerHTML = `
            <div style="font-size: 48px; color: #ff4444;">⚠️</div>
            <p>Failed to connect to camera</p>
            <small style="color: #666;">
                The RTSP URL may be incorrect or the camera may be unreachable.<br>
                Check camera settings and network connectivity.
            </small>
            <button class="btn btn-primary btn-sm" onclick="refreshStream(${cameraId})" style="margin-top: 15px;">
                🔄 Retry Connection
            </button>
        `;
    }
}

function refreshStream(cameraId) {
    showAlert('Stream refreshed! Note: For actual video playback, use VLC or configure FFmpeg streaming.', 'success', 'dashboardAlertContainer');
    // In a real implementation, this would restart the video stream
    loadLiveStreams();
}

function openRTSPInVLC(cameraId, rtspUrl) {
    // Create a VLC-compatible link
    const vlcUrl = `vlc://${rtspUrl.replace('rtsp://', '')}`;
    
    showAlert(
        `Opening in VLC Media Player...\n\nIf VLC doesn't open automatically:\n1. Copy this URL: ${rtspUrl}\n2. Open VLC Media Player\n3. Go to Media → Open Network Stream\n4. Paste the URL and click Play`,
        'success',
        'dashboardAlertContainer'
    );
    
    // Try to open in VLC
    const link = document.createElement('a');
    link.href = vlcUrl;
    link.click();
    
    // Also copy to clipboard
    copyToClipboard(rtspUrl);
}

function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            console.log('RTSP URL copied to clipboard');
        });
    }
}
