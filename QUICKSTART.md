# Quick Setup Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Activate Virtual Environment & Start Server
```bash
cd /Users/govind/Downloads/custom_nvr_backend_optimized
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 2: Open Your Browser
Navigate to: **http://localhost:8000**

### Step 3: Create Account & Start Using
1. Click "Sign Up" tab
2. Create your account
3. Login with your credentials
4. Start managing cameras and recordings!

---

## 📋 What's Included

### ✅ Backend Features
- ✨ User authentication (JWT tokens)
- 📹 Camera management (add, list, delete)
- 🎬 Recording management (add, download, delete)
- 🔒 Secure password hashing
- 📊 RESTful API with FastAPI
- 🗄️ SQLite database (can switch to PostgreSQL)

### ✅ Frontend Features
- 🎨 Modern, responsive web interface
- 👤 User signup and login
- 📸 Camera dashboard
- 🎥 Recordings dashboard with download
- ⚡ Real-time updates
- 🎯 Intuitive UI/UX

---

## 🔑 API Access

### Interactive API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Quick API Test (curl)
```bash
# Signup
curl -X POST "http://localhost:8000/signup" \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"test123","email":"test@example.com"}'

# Login
curl -X POST "http://localhost:8000/token" \
  -d "username=testuser&password=test123"

# Get user profile (replace TOKEN with actual token from login)
curl -X GET "http://localhost:8000/users/me" \
  -H "Authorization: Bearer TOKEN"
```

---

## 📁 Project Structure

```
custom_nvr_backend_optimized/
├── app/                    # Backend Python code
│   ├── main.py            # API endpoints & app config
│   ├── models.py          # Database models
│   ├── schemas.py         # Data validation schemas
│   ├── crud.py            # Database operations
│   ├── auth.py            # Authentication logic
│   ├── deps.py            # Dependency injection
│   └── database.py        # Database connection
├── static/                 # Frontend files
│   ├── index.html         # Main UI
│   └── app.js             # Frontend logic
├── alembic/               # Database migrations
├── db.sqlite              # SQLite database file
└── requirements.txt       # Python dependencies
```

---

## 🎯 Common Tasks

### Add a Camera
1. Login to the web interface
2. Go to "Cameras" tab
3. Click "+ Add Camera"
4. Fill in:
   - Name: e.g., "Front Door"
   - RTSP URL: e.g., "rtsp://192.168.1.100:554/stream"
   - Resolution: 4K, 1080p, or 720p
   - Location: e.g., "Front Entrance"
5. Click "Add Camera"

### Add a Recording
1. Go to "Recordings" tab
2. Click "+ Add Recording"
3. Select camera from dropdown
4. Fill in file path and timestamps
5. Click "Add Recording"

### Download a Recording
1. Go to "Recordings" tab
2. Find the recording you want
3. Click "Download" button
4. File will be downloaded to your browser's download folder

### Delete Items
- Click the red "Delete" button on any camera or recording
- Confirm the deletion
- Item will be removed from database (and file system for recordings)

---

## 🔧 Troubleshooting

### Server Won't Start
```bash
# Make sure you're in the virtual environment
source .venv/bin/activate

# Check if port 8000 is available
lsof -ti:8000 | xargs kill -9

# Restart server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Not Loading
- Check browser console (F12) for errors
- Verify server is running on port 8000
- Try clearing browser cache
- Make sure static files exist in `static/` folder

### Login Issues
- Make sure you've created an account first (Sign Up)
- Check username and password are correct
- Look at browser console for API errors

---

## 🎓 Next Steps

### For Development
1. Add video streaming integration (FFmpeg/WebRTC)
2. Implement motion detection alerts
3. Add user roles and permissions
4. Create mobile app interface
5. Add live camera preview

### For Production
1. Switch to PostgreSQL database
2. Set up HTTPS with SSL certificate
3. Use environment variables for secrets
4. Deploy with Docker
5. Set up automated backups
6. Add monitoring and logging

---

## 📞 Support

- Check the main README.md for detailed documentation
- Visit API docs at http://localhost:8000/docs
- Review code comments for implementation details

---

**Happy Recording! 🎥📹**
