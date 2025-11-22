---
name: python-backend-guidelines
description: Python backend development patterns for Flask applications with Supabase. Use when creating routes, endpoints, API handlers, working with Flask, database operations, Supabase client, authentication, validation, error handling, middleware, logging, or organizing Python backend code.
---

# Python Backend Development Guidelines

## Purpose

Comprehensive guide for building maintainable Flask applications with Supabase integration. Covers routing, error handling, database patterns, authentication, and best practices specific to this project.

## When to Use This Skill

Automatically activates when you:
- Create or modify Flask routes and endpoints
- Work with Supabase database operations
- Implement authentication or authorization
- Add error handling or logging
- Structure backend code
- Work with API request/response handling

---

## Core Principles

### 1. **Separation of Concerns**

**DO:**
- Keep route handlers thin - delegate to service functions
- Put database logic in `supabase_client.py`
- Separate business logic from route definitions
- Use helper functions for complex operations

**DON'T:**
- Put complex business logic directly in route handlers
- Mix database operations with HTTP logic
- Duplicate code across routes

**Example:**
```python
# GOOD: Thin route handler
@app.route('/api/groups', methods=['POST'])
def create_group_endpoint():
    try:
        data = request.get_json()
        group = create_group(data)  # Delegate to service function
        return jsonify(group), 201
    except Exception as e:
        logger.error(f"Error creating group: {e}")
        return jsonify({"error": str(e)}), 500

# BAD: Fat route handler with business logic
@app.route('/api/groups', methods=['POST'])
def create_group_endpoint():
    data = request.get_json()
    supabase = get_supabase_client()
    # ... 50 lines of validation, transformation, database calls
    # All in the route handler - hard to test and maintain
```

### 2. **Consistent Error Handling**

**Pattern:**
```python
try:
    # Main logic
    result = perform_operation()
    return jsonify(result), 200
except ValueError as e:
    # Validation errors - 400
    logger.warning(f"Validation error: {e}")
    return jsonify({"error": str(e)}), 400
except PermissionError as e:
    # Authorization errors - 403
    logger.warning(f"Permission denied: {e}")
    return jsonify({"error": "Permission denied"}), 403
except Exception as e:
    # Unexpected errors - 500
    logger.error(f"Unexpected error: {e}", exc_info=True)
    return jsonify({"error": "Internal server error"}), 500
```

**Key Points:**
- Always log errors with appropriate level (warning for client errors, error for server errors)
- Return appropriate HTTP status codes
- Use `exc_info=True` for unexpected errors to get stack traces
- Never expose sensitive error details to clients

### 3. **Proper Logging**

**Setup:**
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
```

**Usage:**
- `logger.debug()` - Detailed diagnostic info
- `logger.info()` - General informational messages
- `logger.warning()` - Client errors, validation failures
- `logger.error()` - Server errors, unexpected exceptions
- `logger.critical()` - Critical failures requiring immediate attention

### 4. **Input Validation**

**Always validate:**
- Required fields are present
- Data types are correct
- Values are within acceptable ranges
- No SQL injection or XSS vulnerabilities

**Example:**
```python
from werkzeug.utils import secure_filename

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    # Secure the filename
    filename = secure_filename(file.filename)

    # Validate file type
    allowed_extensions = {'.pdf', '.docx', '.txt'}
    if not any(filename.endswith(ext) for ext in allowed_extensions):
        return jsonify({"error": "Invalid file type"}), 400

    # Process file...
```

---

## Flask Patterns

### Route Organization

**Structure:**
```python
# Group related routes together
# Use clear, RESTful URL patterns

# Groups
@app.route('/api/groups', methods=['GET'])
@app.route('/api/groups', methods=['POST'])
@app.route('/api/groups/<int:group_id>', methods=['GET'])
@app.route('/api/groups/<int:group_id>', methods=['PUT'])
@app.route('/api/groups/<int:group_id>', methods=['DELETE'])

# Documents
@app.route('/api/groups/<int:group_id>/documents', methods=['GET'])
@app.route('/api/groups/<int:group_id>/documents', methods=['POST'])
```

### Request Handling

**GET requests:**
```python
@app.route('/api/resource', methods=['GET'])
def get_resource():
    # Query parameters
    page = request.args.get('page', default=1, type=int)
    limit = request.args.get('limit', default=10, type=int)

    # Process and return
    results = fetch_resources(page, limit)
    return jsonify(results), 200
```

**POST/PUT requests:**
```python
@app.route('/api/resource', methods=['POST'])
def create_resource():
    # Get JSON data
    data = request.get_json()

    # Validate required fields
    required = ['name', 'email']
    if not all(field in data for field in required):
        return jsonify({"error": "Missing required fields"}), 400

    # Process and return
    resource = create_new_resource(data)
    return jsonify(resource), 201
```

### Session Management

**Flask session:**
```python
from flask import session

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    group = authenticate_group(data['username'], data['password'])

    if group:
        # Store in session
        session['group_id'] = group['id']
        session['username'] = group['username']
        return jsonify({"message": "Login successful"}), 200

    return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"}), 200
```

**Authentication decorator:**
```python
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'group_id' not in session:
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/protected', methods=['GET'])
@login_required
def protected_route():
    return jsonify({"message": "Access granted"}), 200
```

---

## Supabase Integration

### Client Setup

**Singleton pattern:**
```python
# supabase_client.py
from supabase import create_client, Client
import os

_supabase_client: Client = None

def get_supabase_client() -> Client:
    global _supabase_client
    if _supabase_client is None:
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_ANON_KEY")

        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set")

        _supabase_client = create_client(url, key)

    return _supabase_client
```

### Database Operations

**Query patterns:**
```python
def get_groups():
    """Fetch all groups from database"""
    supabase = get_supabase_client()
    response = supabase.table('groups').select('*').execute()
    return response.data

def get_group_by_id(group_id: int):
    """Fetch single group by ID"""
    supabase = get_supabase_client()
    response = supabase.table('groups') \
        .select('*') \
        .eq('id', group_id) \
        .single() \
        .execute()
    return response.data

def create_group(data: dict):
    """Create new group"""
    supabase = get_supabase_client()
    response = supabase.table('groups') \
        .insert(data) \
        .execute()
    return response.data[0] if response.data else None

def update_group(group_id: int, data: dict):
    """Update existing group"""
    supabase = get_supabase_client()
    response = supabase.table('groups') \
        .update(data) \
        .eq('id', group_id) \
        .execute()
    return response.data[0] if response.data else None

def delete_group(group_id: int):
    """Delete group"""
    supabase = get_supabase_client()
    response = supabase.table('groups') \
        .delete() \
        .eq('id', group_id) \
        .execute()
    return response.data
```

**Error handling with Supabase:**
```python
from supabase import PostgrestAPIError

def safe_database_operation():
    try:
        supabase = get_supabase_client()
        result = supabase.table('groups').select('*').execute()
        return result.data
    except PostgrestAPIError as e:
        logger.error(f"Database error: {e.message}")
        raise ValueError(f"Database operation failed: {e.message}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise
```

### Complex Queries

**Filtering:**
```python
# Multiple conditions
response = supabase.table('groups') \
    .select('*') \
    .eq('active', True) \
    .gte('created_at', '2024-01-01') \
    .order('name', desc=False) \
    .execute()

# Joins
response = supabase.table('groups') \
    .select('*, members(*), documents(*)') \
    .eq('id', group_id) \
    .single() \
    .execute()
```

---

## Configuration Management

### Environment Variables

**Required in `.env`:**
```bash
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_anon_key
FLASK_SECRET_KEY=your_secret_key
ADMIN_USERNAME=admin
ADMIN_PASSWORD_HASH=hashed_password
```

**Loading:**
```python
import os
from dotenv import load_dotenv

# Load at application startup
load_dotenv()

# Access configuration
SUPABASE_URL = os.environ.get("SUPABASE_URL")
FLASK_SECRET_KEY = os.environ.get("FLASK_SECRET_KEY")

# Validate required variables
required_vars = ["SUPABASE_URL", "SUPABASE_ANON_KEY", "FLASK_SECRET_KEY"]
missing = [var for var in required_vars if not os.environ.get(var)]
if missing:
    raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
```

---

## Security Best Practices

### 1. **Password Hashing**

```python
from werkzeug.security import generate_password_hash, check_password_hash

# Creating user
password_hash = generate_password_hash('user_password', method='pbkdf2:sha256')

# Verifying password
is_valid = check_password_hash(stored_hash, user_password)
```

### 2. **Session Security**

```python
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY')
app.config['SESSION_COOKIE_SECURE'] = True  # HTTPS only
app.config['SESSION_COOKIE_HTTPONLY'] = True  # No JS access
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
```

### 3. **CORS Configuration**

```python
from flask_cors import CORS

# Restrictive CORS
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://yourdomain.com"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type"]
    }
})
```

### 4. **Input Sanitization**

```python
from werkzeug.utils import secure_filename
import re

# Sanitize filenames
safe_filename = secure_filename(user_filename)

# Validate input format
email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
if not re.match(email_pattern, email):
    return jsonify({"error": "Invalid email"}), 400
```

---

## Testing

### Unit Tests

```python
import pytest
from api.index import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_get_groups(client):
    response = client.get('/api/groups')
    assert response.status_code == 200
    assert isinstance(response.get_json(), list)

def test_create_group(client):
    data = {"name": "Test Group", "project": "Test Project"}
    response = client.post('/api/groups', json=data)
    assert response.status_code == 201
    assert response.get_json()['name'] == "Test Group"

def test_authentication(client):
    # Test without auth
    response = client.get('/api/protected')
    assert response.status_code == 401

    # Login
    client.post('/api/login', json={
        "username": "test",
        "password": "password"
    })

    # Test with auth
    response = client.get('/api/protected')
    assert response.status_code == 200
```

---

## Common HTTP Status Codes

| Code | Meaning | When to Use |
|------|---------|-------------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST (resource created) |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Invalid input, validation errors |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Authenticated but not authorized |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Resource already exists |
| 500 | Internal Server Error | Unexpected server errors |

---

## Quick Reference

### File Structure

```
presenter_app/
├── api/
│   ├── index.py              # Main Flask application
│   ├── supabase_client.py    # Database operations
│   └── templates/            # HTML templates
├── .env                      # Environment variables (gitignored)
├── requirements.txt          # Python dependencies
└── test_api.py              # Tests
```

### Common Imports

```python
from flask import Flask, request, jsonify, session, render_template
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from supabase import create_client, Client
import logging
import os
```

### Anti-Patterns to Avoid

❌ Direct `print()` statements (use logging)
❌ Hardcoded credentials in code
❌ Missing error handling on database operations
❌ Not validating user input
❌ Returning detailed error messages to clients
❌ Using mutable default arguments
❌ Not using type hints
❌ Missing docstrings on functions

---

**Skill Status**: COMPLETE ✅
**Project Type**: Flask + Supabase
**Lines**: < 500 (following best practices)
