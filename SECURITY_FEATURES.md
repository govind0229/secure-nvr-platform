# 🔒 Security Features Documentation

## Overview

The NVR system now includes enterprise-grade security features:

1. **Encrypted Camera Credentials** - Camera usernames and passwords are encrypted at rest
2. **Role-Based Access Control (RBAC)** - Three user roles with different permission levels
3. **Audit Logging** - Track all user actions for security and compliance
4. **Secure Password Storage** - User passwords hashed with bcrypt
5. **JWT Authentication** - Secure token-based API authentication

---

## 🔐 Encrypted Camera Credentials

### How It Works

Camera credentials (username/password) are **never stored in plaintext**. Instead:

1. **Encryption**: Uses Fernet symmetric encryption (AES-128)
2. **Key Derivation**: PBKDF2 with 100,000 iterations
3. **Storage**: Only encrypted values are stored in database
4. **Runtime**: Credentials are decrypted only when needed to connect to camera

### Adding a Camera with Encrypted Credentials

**API Endpoint**: `POST /cameras/secure`

```json
{
  "name": "Front Door Camera",
  "camera_host": "192.168.1.64",
  "camera_port": 554,
  "camera_username": "admin",
  "camera_password": "MySecurePassword123!",
  "stream_path": "/stream1",
  "resolution": "1920x1080",
  "location": "Front Entrance",
  "manufacturer": "Hikvision",
  "model": "DS-2CD2142FWD-I",
  "is_active": true
}
```

**What Gets Stored**:
- ✅ `camera_username_encrypted`: "gAAAAABh..."  (encrypted)
- ✅ `camera_password_encrypted`: "gAAAAABh..."  (encrypted)
- ✅ `rtsp_url`: "rtsp://admin:****@192.168.1.64:554/stream1"  (password masked)
- ❌ Plaintext password: **NEVER stored**

### Updating Camera Credentials

**API Endpoint**: `PATCH /cameras/{id}/secure`

```json
{
  "camera_password": "NewPassword456!"
}
```

Only updates the specified fields. Password is re-encrypted before storage.

### Security Benefits

- **Protection at Rest**: Database breach won't expose camera passwords
- **Granular Access**: Only authorized code can decrypt credentials
- **Audit Trail**: Changes to camera settings are logged
- **No Plaintext Logs**: Passwords never appear in logs or error messages

---

## 👥 Role-Based Access Control (RBAC)

### User Roles

| Role | Permissions | Use Case |
|------|-------------|----------|
| **Admin** | Full access to everything | System administrators |
| **Operator** | Manage cameras & recordings, view streams | Security operators |
| **Viewer** | View streams & recordings only | Monitors, guests |

### Detailed Permissions

#### Admin Role
- ✅ Create/edit/delete users
- ✅ Manage user roles
- ✅ Create/edit/delete cameras
- ✅ View all camera credentials
- ✅ Create/edit/delete recordings
- ✅ View audit logs
- ✅ Change system settings
- ✅ View all streams

#### Operator Role
- ✅ Create/edit/delete cameras (no credential viewing)
- ✅ Create/edit/delete recordings
- ✅ Start/stop recordings
- ✅ View all streams
- ❌ Manage users
- ❌ View camera passwords
- ❌ View full audit logs

#### Viewer Role
- ✅ View active camera streams
- ✅ View non-archived recordings
- ✅ Download recordings
- ❌ Add/edit/delete anything
- ❌ View camera credentials
- ❌ View audit logs

### Assigning Roles

When creating a user:

```json
POST /signup
{
  "username": "john_operator",
  "password": "SecurePass123!",
  "email": "john@example.com",
  "full_name": "John Operator",
  "role": "operator"
}
```

When updating a user (Admin only):

```json
PATCH /users/{id}
{
  "role": "viewer"
}
```

### Role Enforcement

Roles are enforced at multiple levels:

1. **API Level**: Endpoints check user role before execution
2. **Database Level**: Queries filter based on role permissions
3. **UI Level**: Interface hides/shows features based on role

---

## 📋 Audit Logging

### What Gets Logged

Every significant action is recorded:

- **Camera Access**: View stream, connect to camera
- **Recording Actions**: Create, download, delete, archive
- **Camera Management**: Add, edit, delete cameras
- **User Actions**: Login, logout, role changes
- **Settings Changes**: System configuration updates

### Audit Log Entry Structure

```json
{
  "id": 123,
  "user_id": 5,
  "action": "view_stream",
  "resource_type": "camera",
  "resource_id": 10,
  "details": "{\"camera_name\": \"Front Door\", \"duration_seconds\": 45}",
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "timestamp": "2025-10-06T10:30:00Z"
}
```

### Viewing Audit Logs

**API Endpoint**: `GET /audit-logs`

Query parameters:
- `user_id`: Filter by specific user
- `resource_type`: Filter by resource (camera, recording, user)
- `skip`: Pagination offset
- `limit`: Number of results

```bash
# Get all audit logs
GET /audit-logs?limit=50

# Get logs for specific user
GET /audit-logs?user_id=5

# Get all camera-related actions
GET /audit-logs?resource_type=camera
```

### Audit Log Actions

| Action | Description | Resource Type |
|--------|-------------|---------------|
| `login` | User logged in | user |
| `logout` | User logged out | user |
| `view_stream` | Viewed camera stream | camera |
| `download_recording` | Downloaded recording | recording |
| `delete_recording` | Deleted recording | recording |
| `create_camera` | Added new camera | camera |
| `edit_camera` | Modified camera settings | camera |
| `delete_camera` | Removed camera | camera |
| `change_role` | Modified user role | user |
| `archive_recording` | Archived recording | recording |

### Compliance & Retention

- **Retention**: Audit logs are kept indefinitely by default
- **Export**: Can export logs to CSV for external analysis
- **Immutable**: Audit logs cannot be edited or deleted (Admin can archive them)
- **Searchable**: Full-text search across all log fields

---

## 🔑 Password Security

### User Passwords

- **Algorithm**: Bcrypt with auto-generated salt
- **Work Factor**: 12 rounds (configurable)
- **Storage**: Only hashed passwords stored
- **Validation**: Passwords checked via constant-time comparison

### Password Requirements

Recommended (can be enforced in frontend):
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

### Password Change

```json
POST /users/me/change-password
{
  "old_password": "CurrentPass123!",
  "new_password": "NewSecurePass456!"
}
```

---

## 🌐 API Security

### JWT Authentication

All API requests require a valid JWT token:

```bash
# Login to get token
POST /token
Content-Type: application/x-www-form-urlencoded

username=admin&password=SecurePass123!

# Response
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}

# Use token in subsequent requests
GET /cameras
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Token Configuration

- **Algorithm**: HS256
- **Expiration**: 60 minutes (configurable)
- **Secret**: Stored in environment variable
- **Refresh**: Clients must re-authenticate after expiration

---

## 🛡️ Best Practices

### For Administrators

1. **Use Strong Passwords**: Enable password policies
2. **Limit Admin Access**: Only assign admin role when necessary
3. **Review Audit Logs**: Regularly check for suspicious activity
4. **Rotate Secrets**: Change `SECRET_KEY` and `ENCRYPTION_SECRET` periodically
5. **Enable HTTPS**: Always use TLS in production
6. **Backup Encrypted**: Backup database includes encrypted credentials

### For Developers

1. **Never Log Passwords**: Use `mask_password()` utility
2. **Validate Input**: Check all user inputs
3. **Use Prepared Statements**: Prevent SQL injection (SQLAlchemy handles this)
4. **Rate Limiting**: Implement in production
5. **Error Messages**: Don't expose system details

### Environment Variables

```bash
# .env file
SECRET_KEY=your-jwt-secret-key-min-32-chars
ENCRYPTION_SECRET=your-encryption-secret-key-min-32-chars
DATABASE_URL=sqlite:///./db.sqlite
```

**Important**: Change these in production!

---

## 🚀 Migration Guide

### Upgrading from Previous Version

If you have existing cameras with plaintext credentials:

1. **Backup Database**:
   ```bash
   cp db.sqlite db.sqlite.backup
   ```

2. **Run Migration**:
   ```bash
   alembic upgrade head
   ```

3. **Migrate Cameras** (optional script):
   ```python
   # migrate_cameras.py
   from app.database import SessionLocal
   from app.models import Camera
   from app.encryption import encrypt_string
   import re
   
   db = SessionLocal()
   cameras = db.query(Camera).all()
   
   for camera in cameras:
       if camera.rtsp_url and not camera.camera_username_encrypted:
           # Parse RTSP URL: rtsp://username:password@host:port/path
           match = re.match(r'rtsp://([^:]+):([^@]+)@([^:]+):(\d+)(.+)', camera.rtsp_url)
           if match:
               username, password, host, port, path = match.groups()
               camera.camera_host = host
               camera.camera_port = int(port)
               camera.stream_path = path
               camera.camera_username_encrypted = encrypt_string(username)
               camera.camera_password_encrypted = encrypt_string(password)
               print(f"Migrated camera: {camera.name}")
   
   db.commit()
   db.close()
   ```

### Rolling Back

If you need to revert:

```bash
alembic downgrade 0001_create_tables
```

**Warning**: This will remove encryption, audit logs, and roles!

---

## 📊 Dashboard & Statistics

### Endpoint: `GET /dashboard/stats`

Returns overview of system:

```json
{
  "total_cameras": 15,
  "active_cameras": 12,
  "total_recordings": 450,
  "total_storage_mb": 125000.5,
  "recent_activities": [
    {
      "id": 1001,
      "user_id": 3,
      "action": "view_stream",
      "resource_type": "camera",
      "resource_id": 5,
      "timestamp": "2025-10-06T14:30:00Z"
    }
  ]
}
```

---

## 🧪 Testing Security Features

### Test Camera Encryption

```bash
# Add camera with credentials
curl -X POST http://localhost:8000/cameras/secure \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Camera",
    "camera_host": "192.168.1.100",
    "camera_port": 554,
    "camera_username": "admin",
    "camera_password": "test123",
    "stream_path": "/stream1"
  }'

# Check database - password should be encrypted
sqlite3 db.sqlite "SELECT camera_password_encrypted FROM cameras WHERE name='Test Camera';"
# Output: gAAAAABh... (encrypted value)
```

### Test Role Permissions

```bash
# Login as viewer
curl -X POST http://localhost:8000/token \
  -d "username=viewer_user&password=pass123"

# Try to delete camera (should fail)
curl -X DELETE http://localhost:8000/cameras/1 \
  -H "Authorization: Bearer $VIEWER_TOKEN"
# Response: 403 Forbidden
```

### Test Audit Logging

```bash
# Perform action
curl -X GET http://localhost:8000/cameras/1/stream \
  -H "Authorization: Bearer $TOKEN"

# Check audit log
curl -X GET http://localhost:8000/audit-logs?resource_type=camera \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

---

## ❓ FAQ

**Q: What happens if I lose the encryption key?**  
A: Camera passwords cannot be recovered. You'll need to reconfigure cameras with new credentials.

**Q: Can I export camera credentials?**  
A: Only Admins can export (decrypted) for backup purposes via special endpoint.

**Q: Are audit logs encrypted?**  
A: Audit logs are stored in plaintext for searchability. They don't contain passwords.

**Q: How do I rotate encryption keys?**  
A: Re-encrypt all credentials with new key using provided migration script.

**Q: What if a user forgets their password?**  
A: Admin must reset it. No password recovery (by design).

---

## 📞 Support

For security concerns or questions:
- Check documentation: README.md, STREAMING_GUIDE.md
- Report security issues responsibly
- Don't post credentials or encryption keys in public forums

---

**Last Updated**: October 6, 2025  
**Version**: 2.0.0 (Security Features Release)
