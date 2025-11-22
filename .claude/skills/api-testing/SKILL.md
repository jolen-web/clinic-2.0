---
name: api-testing
description: Testing Python Flask API endpoints using pytest. Use when creating tests, writing unit tests, integration tests, testing routes, endpoints, API handlers, mocking Supabase, testing authentication, file uploads, validation, or debugging test failures.
---

# API Testing Guidelines

## Purpose

Comprehensive guide for writing effective tests for Flask applications using pytest. Covers unit tests, integration tests, mocking, fixtures, and best practices for testing API endpoints.

## When to Use This Skill

Automatically activates when you:
- Create or modify test files
- Write unit or integration tests
- Test API endpoints and routes
- Mock database operations (Supabase)
- Test authentication flows
- Validate error handling
- Debug test failures

---

## Core Principles

### 1. **Test Pyramid**

Build tests in layers:
- **Unit Tests (70%)**: Test individual functions and logic
- **Integration Tests (20%)**: Test API endpoints with mocked dependencies
- **E2E Tests (10%)**: Test complete workflows (minimal)

### 2. **AAA Pattern**

Structure tests using Arrange-Act-Assert:

```python
def test_create_group():
    # Arrange: Set up test data and mocks
    data = {"group_name": "Test Group", "project_title": "Test"}

    # Act: Perform the action
    response = client.post('/api/groups', json=data)

    # Assert: Verify the results
    assert response.status_code == 201
    assert response.get_json()['group_name'] == "Test Group"
```

### 3. **Test Independence**

Each test should:
- Run independently
- Not depend on other tests
- Clean up after itself
- Use fresh fixtures

---

## Pytest Setup

### Project Structure

```
presenter_app/
├── api/
│   ├── index.py
│   └── supabase_client.py
├── test_api.py              # Main test file
├── tests/                   # Or organized tests
│   ├── __init__.py
│   ├── conftest.py         # Shared fixtures
│   ├── test_groups.py
│   ├── test_documents.py
│   └── test_auth.py
└── pytest.ini              # Pytest configuration
```

### Configuration (pytest.ini)

```ini
[pytest]
testpaths = tests
python_files = test_*.py *_test.py
python_classes = Test*
python_functions = test_*
addopts =
    -v                      # Verbose output
    --tb=short             # Shorter traceback format
    --strict-markers       # Raise error on unknown markers
    --disable-warnings     # Cleaner output
markers =
    unit: Unit tests
    integration: Integration tests
    slow: Slow tests
```

### Required Environment Setup

```python
import os
import pytest

# Set environment variables BEFORE importing app
os.environ['FLASK_SECRET_KEY'] = 'test_secret_key_for_testing_only'
os.environ['SUPABASE_URL'] = 'https://test.supabase.co'
os.environ['SUPABASE_ANON_KEY'] = 'test_anon_key'
os.environ['VERCEL_ENV'] = 'development'

from api.index import app
```

---

## Fixtures

### Flask Test Client

```python
@pytest.fixture
def client():
    """Create Flask test client with testing config."""
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF for testing

    with app.test_client() as test_client:
        yield test_client
```

### Mock Supabase Client

```python
from unittest.mock import MagicMock

@pytest.fixture
def mock_supabase(monkeypatch):
    """Mock Supabase client for all database operations."""
    mock_client = MagicMock()

    # Mock table operations
    mock_table = MagicMock()
    mock_client.table.return_value = mock_table

    # Mock select chain (for queries)
    mock_select = MagicMock()
    mock_table.select.return_value = mock_select
    mock_select.execute.return_value = MagicMock(data=[])
    mock_select.eq.return_value = mock_select
    mock_select.single.return_value = mock_select

    # Mock insert chain
    mock_insert = MagicMock()
    mock_table.insert.return_value = mock_insert
    mock_insert.execute.return_value = MagicMock(
        data=[{"id": "test-id", "name": "Test"}]
    )

    # Mock update chain
    mock_update = MagicMock()
    mock_table.update.return_value = mock_update
    mock_update.eq.return_value = mock_update
    mock_update.execute.return_value = MagicMock(data=[])

    # Mock delete chain
    mock_delete = MagicMock()
    mock_table.delete.return_value = mock_delete
    mock_delete.eq.return_value = mock_delete
    mock_delete.execute.return_value = MagicMock(data=[])

    # Mock RPC calls
    mock_rpc = MagicMock()
    mock_client.rpc.return_value = mock_rpc
    mock_rpc.execute.return_value = MagicMock(data=None)

    # Replace the get_supabase_client function
    monkeypatch.setattr('api.index.get_supabase_client',
                       lambda: mock_client)

    return mock_client
```

### Session Fixture (Authentication)

```python
@pytest.fixture
def authenticated_client(client):
    """Client with authenticated session."""
    with client.session_transaction() as session:
        session['group_id'] = 'test-group-id'
        session['username'] = 'test-user'

    return client
```

### Sample Data Fixtures

```python
@pytest.fixture
def sample_group():
    """Sample group data for testing."""
    return {
        "id": "group-123",
        "group_name": "Test Group",
        "project_title": "Test Project",
        "members": ["Alice", "Bob"]
    }

@pytest.fixture
def sample_document():
    """Sample document data for testing."""
    return {
        "id": "doc-123",
        "group_id": "group-123",
        "document_title": "Test Document",
        "file_path": "/uploads/test.pdf"
    }
```

---

## Testing Patterns

### GET Endpoint Tests

```python
def test_get_all_groups(client, mock_supabase):
    """Test fetching all groups."""
    # Arrange: Mock return data
    mock_supabase.table.return_value.select.return_value.execute.return_value = MagicMock(
        data=[
            {"id": "1", "group_name": "Group 1"},
            {"id": "2", "group_name": "Group 2"}
        ]
    )

    # Act
    response = client.get('/api/groups')

    # Assert
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2
    assert data[0]['group_name'] == "Group 1"


def test_get_group_by_id(client, mock_supabase, sample_group):
    """Test fetching single group."""
    mock_supabase.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value = MagicMock(
        data=sample_group
    )

    response = client.get('/api/groups/group-123')

    assert response.status_code == 200
    assert response.get_json()['group_name'] == "Test Group"


def test_get_group_not_found(client, mock_supabase):
    """Test fetching non-existent group."""
    mock_supabase.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value = MagicMock(
        data=None
    )

    response = client.get('/api/groups/nonexistent')

    assert response.status_code == 404
    assert 'not found' in response.get_json()['error'].lower()
```

### POST Endpoint Tests

```python
def test_create_group_valid(client, mock_supabase):
    """Test creating group with valid data."""
    # Arrange
    data = {
        "group_name": "New Group",
        "project_title": "New Project",
        "members": ["Alice", "Bob"]
    }

    mock_supabase.table.return_value.insert.return_value.execute.return_value = MagicMock(
        data=[{**data, "id": "new-id"}]
    )

    # Act
    response = client.post('/api/groups', json=data)

    # Assert
    assert response.status_code == 201
    result = response.get_json()
    assert result['group_name'] == "New Group"


def test_create_group_missing_required_field(client, mock_supabase):
    """Test creating group without required field."""
    data = {
        "project_title": "Project"  # Missing group_name
    }

    response = client.post('/api/groups', json=data)

    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_create_group_empty_json(client, mock_supabase):
    """Test creating group with empty body."""
    response = client.post('/api/groups', json={})

    assert response.status_code == 400


def test_create_group_invalid_data_type(client, mock_supabase):
    """Test creating group with wrong data types."""
    data = {
        "group_name": "Test",
        "members": "not a list"  # Should be array
    }

    response = client.post('/api/groups', json=data)

    assert response.status_code == 400
    assert 'members must be a list' in response.get_json()['error']
```

### PUT/PATCH Endpoint Tests

```python
def test_update_group(client, mock_supabase):
    """Test updating group."""
    update_data = {"project_title": "Updated Project"}

    mock_supabase.table.return_value.update.return_value.eq.return_value.execute.return_value = MagicMock(
        data=[{"id": "group-123", **update_data}]
    )

    response = client.put('/api/groups/group-123', json=update_data)

    assert response.status_code == 200
    assert response.get_json()['project_title'] == "Updated Project"
```

### DELETE Endpoint Tests

```python
def test_delete_group(client, mock_supabase):
    """Test deleting group."""
    mock_supabase.table.return_value.delete.return_value.eq.return_value.execute.return_value = MagicMock(
        data=[{"id": "group-123"}]
    )

    response = client.delete('/api/groups/group-123')

    assert response.status_code == 204
```

---

## Authentication Testing

### Login Tests

```python
def test_login_success(client, mock_supabase):
    """Test successful login."""
    # Mock database to return user
    mock_supabase.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value = MagicMock(
        data={
            "id": "user-123",
            "username": "testuser",
            "password_hash": generate_password_hash("password123")
        }
    )

    response = client.post('/api/login', json={
        "username": "testuser",
        "password": "password123"
    })

    assert response.status_code == 200

    # Verify session
    with client.session_transaction() as session:
        assert session.get('group_id') == "user-123"


def test_login_invalid_credentials(client, mock_supabase):
    """Test login with wrong password."""
    mock_supabase.table.return_value.select.return_value.eq.return_value.single.return_value.execute.return_value = MagicMock(
        data=None
    )

    response = client.post('/api/login', json={
        "username": "testuser",
        "password": "wrongpassword"
    })

    assert response.status_code == 401


def test_logout(authenticated_client):
    """Test logout."""
    response = authenticated_client.post('/api/logout')

    assert response.status_code == 200

    # Verify session cleared
    with authenticated_client.session_transaction() as session:
        assert 'group_id' not in session
```

### Protected Route Tests

```python
def test_protected_route_without_auth(client):
    """Test accessing protected route without authentication."""
    response = client.get('/api/protected')

    assert response.status_code == 401


def test_protected_route_with_auth(authenticated_client):
    """Test accessing protected route with authentication."""
    response = authenticated_client.get('/api/protected')

    assert response.status_code == 200
```

---

## File Upload Testing

```python
from io import BytesIO

def test_upload_document_success(client, mock_supabase):
    """Test successful file upload."""
    data = {
        'document_title': 'Test Document',
        'file': (BytesIO(b'PDF content'), 'document.pdf')
    }

    mock_supabase.table.return_value.insert.return_value.execute.return_value = MagicMock(
        data=[{"id": "doc-123", "document_title": "Test Document"}]
    )

    response = client.post(
        '/api/groups/group-123/documents',
        data=data,
        content_type='multipart/form-data'
    )

    assert response.status_code == 201


def test_upload_document_no_file(client, mock_supabase):
    """Test upload without file."""
    response = client.post(
        '/api/groups/group-123/documents',
        data={'document_title': 'Test'}
    )

    assert response.status_code == 400
    assert 'file' in response.get_json()['error'].lower()


def test_upload_document_invalid_type(client, mock_supabase):
    """Test upload with invalid file type."""
    data = {
        'document_title': 'Test',
        'file': (BytesIO(b'exe content'), 'virus.exe')
    }

    response = client.post(
        '/api/groups/group-123/documents',
        data=data,
        content_type='multipart/form-data'
    )

    assert response.status_code == 400
    assert 'not allowed' in response.get_json()['error'].lower()
```

---

## Unit Tests (Non-Endpoint)

### Testing Utility Functions

```python
def test_validate_input_valid():
    """Test input validation with valid data."""
    is_valid, msg = validate_input("Valid text", 100, "field_name")

    assert is_valid is True
    assert msg == ""


def test_validate_input_empty():
    """Test validation with empty input."""
    is_valid, msg = validate_input("", 100, "field_name")

    assert is_valid is False
    assert "empty" in msg.lower()


def test_validate_input_too_long():
    """Test validation with too long input."""
    is_valid, msg = validate_input("x" * 300, 100, "field_name")

    assert is_valid is False
    assert "too long" in msg.lower()


def test_allowed_file():
    """Test file type validation."""
    assert allowed_file('document.pdf', 'application/pdf') is True
    assert allowed_file('document.txt', 'text/plain') is True
    assert allowed_file('script.exe', 'application/octet-stream') is False
    assert allowed_file('image.png', 'image/png') is False
```

---

## Parametrized Tests

Use `@pytest.mark.parametrize` for testing multiple inputs:

```python
@pytest.mark.parametrize("filename,mimetype,expected", [
    ('document.pdf', 'application/pdf', True),
    ('file.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', True),
    ('spreadsheet.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', True),
    ('script.exe', 'application/octet-stream', False),
    ('image.png', 'image/png', False),
    ('noextension', None, False),
])
def test_allowed_file_parametrized(filename, mimetype, expected):
    """Test file validation with multiple inputs."""
    assert allowed_file(filename, mimetype) == expected


@pytest.mark.parametrize("status_code,message", [
    (400, "Bad Request"),
    (401, "Unauthorized"),
    (403, "Forbidden"),
    (404, "Not Found"),
    (500, "Internal Server Error"),
])
def test_error_responses(client, status_code, message):
    """Test various error responses."""
    # Setup route that returns specific status
    # ... test implementation
```

---

## Mocking Best Practices

### Mocking External Services

```python
from unittest.mock import patch, MagicMock

@patch('api.index.requests.post')
def test_external_api_call(mock_post, client):
    """Test endpoint that calls external API."""
    # Mock external API response
    mock_post.return_value = MagicMock(
        status_code=200,
        json=lambda: {"success": True}
    )

    response = client.post('/api/external-action')

    assert response.status_code == 200
    mock_post.assert_called_once()
```

### Mocking File Operations

```python
from unittest.mock import mock_open, patch

@patch('builtins.open', mock_open(read_data='file content'))
def test_read_config_file():
    """Test function that reads a file."""
    result = read_config()

    assert 'file content' in result
```

---

## Test Organization

### Test Markers

```python
@pytest.mark.unit
def test_utility_function():
    """Unit test for utility function."""
    pass

@pytest.mark.integration
def test_api_endpoint(client):
    """Integration test for API."""
    pass

@pytest.mark.slow
def test_complex_operation(client):
    """Test that takes longer to run."""
    pass

# Run specific markers:
# pytest -m unit
# pytest -m "not slow"
```

### Test Classes

```python
class TestGroupAPI:
    """Test suite for group-related endpoints."""

    def test_create_group(self, client, mock_supabase):
        """Test group creation."""
        pass

    def test_get_group(self, client, mock_supabase):
        """Test fetching group."""
        pass

    def test_update_group(self, client, mock_supabase):
        """Test updating group."""
        pass

    def test_delete_group(self, client, mock_supabase):
        """Test deleting group."""
        pass
```

---

## Running Tests

### Command Line

```bash
# Run all tests
pytest

# Run specific file
pytest test_api.py

# Run specific test
pytest test_api.py::test_create_group

# Run with coverage
pytest --cov=api --cov-report=html

# Run in verbose mode
pytest -v

# Run only failed tests
pytest --lf

# Stop on first failure
pytest -x

# Run tests matching pattern
pytest -k "create_group"

# Run with markers
pytest -m integration
```

### Coverage Reports

```bash
# Install coverage
pip install pytest-cov

# Run with coverage
pytest --cov=api --cov-report=term-missing

# Generate HTML report
pytest --cov=api --cov-report=html
# Opens htmlcov/index.html
```

---

## Common Testing Patterns

### Testing Error Handling

```python
def test_database_error_handling(client, mock_supabase):
    """Test graceful handling of database errors."""
    # Make database operation raise exception
    mock_supabase.table.return_value.select.side_effect = Exception("DB Error")

    response = client.get('/api/groups')

    assert response.status_code == 500
    assert 'error' in response.get_json()
```

### Testing Validation

```python
@pytest.mark.parametrize("data,expected_error", [
    ({}, "group_name"),
    ({"group_name": ""}, "empty"),
    ({"group_name": "x" * 300}, "too long"),
    ({"group_name": "Test", "members": "not list"}, "must be a list"),
    ({"group_name": "Test", "members": ["x"] * 60}, "too many"),
])
def test_create_group_validation(client, data, expected_error):
    """Test various validation scenarios."""
    response = client.post('/api/groups', json=data)

    assert response.status_code == 400
    assert expected_error in response.get_json()['error'].lower()
```

---

## Quick Reference

### Test Checklist

For each endpoint, test:
- [ ] Happy path (200/201 response)
- [ ] Missing required fields (400)
- [ ] Invalid data types (400)
- [ ] Authentication required (401)
- [ ] Permission denied (403)
- [ ] Resource not found (404)
- [ ] Database errors (500)
- [ ] Edge cases (empty arrays, null values, etc.)

### Common Assertions

```python
# Status codes
assert response.status_code == 200

# JSON response
assert response.get_json()['key'] == 'value'
assert 'error' in response.get_json()

# Response data types
assert isinstance(response.get_json(), list)

# Response contains
assert 'error' in response.data.lower()

# Mock calls
mock.assert_called_once()
mock.assert_called_with('arg')
mock.assert_not_called()
```

---

**Skill Status**: COMPLETE ✅
**Testing Framework**: pytest
**Lines**: < 500
