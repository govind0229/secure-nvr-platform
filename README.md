# Custom NVR Backend with Web Frontend 🎥

A complete Network Video Recorder (NVR) system with FastAPI backend and modern web frontend for managing cameras and recordings.

## Features

### Backend
- **FastAPI REST API** with JWT authentication
- **User Management**: Signup, login, and profile
- **Camera Management**: Add, list, and delete cameras
- **Recording Management**: Track, download, and delete recordings
- **Live Streaming**: RTSP camera stream support
- **SQLAlchemy ORM** with SQLite (dev) or PostgreSQL (production)
- **Alembic** for database migrations
- **Docker** support for containerized deployment

### Frontend
- **Modern Web Interface** with responsive design
- **User Authentication**: Login and signup forms
- **Live Streaming Tab**: View multiple camera feeds with status indicators
- **Dashboard**: View and manage cameras and recordings
- **Recording Operations**: Download and delete recordings
- **Camera Operations**: Add and manage cameras
- **Real-time Updates**: Dynamic UI with JavaScript

## Quick Start (SQLite - Development)

### 1. Setup Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python -c "from app.database import Base, engine; import app.models as m; Base.metadata.create_all(bind=engine)"
```

### 3. Start the Server
```bash
# Make sure .venv is activated
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access the Application
Open your browser and navigate to:
- **Frontend**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /signup` - Create new user account
  ```json
  {
    "username": "john",
    "password": "secret123",
    "email": "john@example.com",
    "full_name": "John Doe"
  }
  ```

- `POST /token` - Login and get JWT token
  - Form data: `username` and `password`
  - Returns: `{"access_token": "...", "token_type": "bearer"}`

- `GET /users/me` - Get current user profile
  - Header: `Authorization: Bearer <token>`

### Cameras
- `GET /cameras` - List all cameras
- `POST /cameras` - Add new camera
  ```json
  {
    "name": "Front Door",
    "rtsp_url": "rtsp://192.168.1.100:554/stream",
    "resolution": "4K",
    "location": "Front Entrance"
  }
  ```
- `DELETE /cameras/{camera_id}` - Delete camera

### Recordings
- `GET /recordings` - List all recordings
- `GET /recordings?camera_id=1` - List recordings for specific camera
- `POST /recordings` - Add new recording
  ```json
  {
    "camera_id": 1,
    "file_path": "/recordings/camera1_20231005.mp4",
    "start_time": "2023-10-05T10:00:00",
    "end_time": "2023-10-05T11:00:00",
    "duration": 3600,
    "size_mb": 1024.5
  }
  ```
- `DELETE /recordings/{recording_id}` - Delete recording (file + database)
- `GET /recordings/{recording_id}/download` - Download recording file

### Live Streaming
- `GET /cameras/{camera_id}/stream` - Get camera stream information and URLs
- `GET /stream/status` - Get status of all camera streams with details

## Database Schema

### Users Table
- `id` - Primary key
- `username` - Unique username
- `email` - User email (optional)
- `full_name` - Full name (optional)
- `hashed_password` - Bcrypt hashed password
- `is_active` - Account status
- `is_superuser` - Admin flag
- `created_at` - Account creation timestamp

### Cameras Table
- `id` - Primary key
- `name` - Camera name
- `rtsp_url` - RTSP stream URL
- `resolution` - Video resolution (4K, 1080p, etc.)
- `location` - Physical location
- `is_active` - Camera status
- `added_on` - Registration timestamp

### Recordings Table
- `id` - Primary key
- `camera_id` - Foreign key to cameras
- `file_path` - Path to recording file
- `start_time` - Recording start timestamp
- `end_time` - Recording end timestamp
- `duration` - Duration in seconds
- `size_mb` - File size in megabytes

## Production Deployment

### Using Alembic with PostgreSQL

1. Update `.env` file:
```env
DATABASE_URL=postgresql://nvr:nvrpass@localhost:5432/nvrdb
SECRET_KEY=your-secret-key-here
```

2. Run migrations:
```bash
alembic upgrade head
```

### Using Docker Compose

```bash
docker-compose up --build
```

Access at http://localhost:8000

## Project Structure

```
custom_nvr_backend_optimized/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app & endpoints
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── crud.py          # Database operations
│   ├── auth.py          # JWT & password handling
│   ├── deps.py          # Dependencies (DB session, auth)
│   └── database.py      # Database connection
├── static/
│   ├── index.html       # Frontend HTML
│   └── app.js           # Frontend JavaScript
├── alembic/             # Database migrations
├── requirements.txt     # Python dependencies
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Frontend Usage

### 1. Create Account
- Click "Sign Up" tab
- Fill in username, email (optional), full name (optional), and password
- Click "Sign Up" button

### 2. Login
- Enter your username and password
- Click "Login" button

### 3. View Live Streams
- Default view shows "🔴 Live Streaming" tab
- See all camera feeds in a grid layout
- View camera status (Live/Offline) with indicators
- Click "Open in VLC" to watch stream in VLC Media Player
- Click "Refresh" to reload stream information
- See RTSP URLs, location, and resolution for each camera

📺 **Note:** For browser-based video playback, see [STREAMING_GUIDE.md](STREAMING_GUIDE.md) for setup instructions.

### 4. Manage Cameras
- Go to "Cameras" tab
- Click "+ Add Camera" to add new camera
- Enter camera details (name, RTSP URL, resolution, location)
- Click "Delete" to remove cameras

### 5. Manage Recordings
- Go to "Recordings" tab
- Click "+ Add Recording" to add new recording
- Select camera, file path, and recording details
- Click "Download" to download recording files
- Click "Delete" to remove recordings

## Security Notes

⚠️ **Important for Production:**
- Change `SECRET_KEY` in your environment variables
- Use PostgreSQL instead of SQLite
- Enable HTTPS with reverse proxy (nginx/Caddy)
- Update CORS settings to restrict allowed origins
- Use strong passwords and secure password policies
- Implement rate limiting for API endpoints
- Regular backups of database and recordings

## Development

### Adding New Features

1. **Add Database Model**: Update `app/models.py`
2. **Create Schema**: Update `app/schemas.py`
3. **Add CRUD Operations**: Update `app/crud.py`
4. **Create Endpoint**: Update `app/main.py`
5. **Update Frontend**: Modify `static/index.html` and `static/app.js`

### Running Tests

```bash
pytest
```

## Troubleshooting

### Port 8000 Already in Use
```bash
# Find process using port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Database Issues
```bash
# Reset SQLite database
rm db.sqlite
python -c "from app.database import Base, engine; import app.models as m; Base.metadata.create_all(bind=engine)"
```

### Frontend Not Loading
- Check browser console for errors
- Verify API URL in `static/app.js` matches your server
- Ensure CORS is properly configured

## License

MIT License - Feel free to use this project for your NVR needs!

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

