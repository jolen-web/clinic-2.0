# Testing Guide for Presenter App

## Overview

This document provides comprehensive testing guidelines for the Presenter App. The test suite includes unit tests, integration tests, and API endpoint tests covering the core functionality of the application.

## Test Suite Structure

```
tests/
├── __init__.py                 # Test package initialization
├── conftest.py                 # Pytest fixtures and configuration
├── test_supabase_client.py    # Database layer tests (87 tests)
├── test_api_routes.py         # Flask API endpoint tests (20 tests)
├── test_authentication.py     # Auth & authorization tests (19 tests)
└── test_file_operations.py    # File handling tests (25 tests)
```

## Running Tests

### Run All Tests
```bash
python3 -m pytest tests/
```

### Run Tests with Verbose Output
```bash
python3 -m pytest tests/ -v
```

### Run Specific Test File
```bash
python3 -m pytest tests/test_authentication.py -v
```

### Run Specific Test Class
```bash
python3 -m pytest tests/test_authentication.py::TestAdminAuthentication -v
```

### Run Specific Test Function
```bash
python3 -m pytest tests/test_authentication.py::TestAdminAuthentication::test_admin_login_valid_email_password -v
```

### Run Tests by Marker
```bash
# Run only unit tests
python3 -m pytest tests/ -m unit

# Run only auth tests
python3 -m pytest tests/ -m auth

# Run only database tests
python3 -m pytest tests/ -m database
```

## Coverage Reports

### Generate Coverage Report in Terminal
```bash
python3 -m pytest tests/ --cov=. --cov-report=term-missing
```

### Generate HTML Coverage Report
```bash
python3 -m pytest tests/ --cov=. --cov-report=html
# Open htmlcov/index.html in browser
```

### View Coverage Statistics
```bash
python3 -m pytest tests/ --cov=. --cov-report=term-missing:skip-covered
```

## Test Categories

### 1. Database Layer Tests (`test_supabase_client.py`)
Tests for Supabase client operations and database interactions.

**Coverage:**
- Group operations (create, read, delete)
- Student operations (assignment, ungrouped queries)
- Group member operations
- Submissions
- Input validation

**Key Classes:**
- `TestGroupOperations` - Group CRUD operations
- `TestStudentOperations` - Student management
- `TestGroupMemberOperations` - Member list management
- `TestSubmissionOperations` - Submission tracking
- `TestInputValidation` - Input validation

### 2. API Routes Tests (`test_api_routes.py`)
Tests for Flask API endpoints and HTTP routes.

**Coverage:**
- Group-related routes
- Student-related routes
- Group member routes
- Authentication routes
- Error handling
- Submission routes

**Key Classes:**
- `TestGroupRoutes` - Group management endpoints
- `TestStudentRoutes` - Student endpoints
- `TestGroupMemberRoutes` - Member management endpoints
- `TestAuthenticationRoutes` - Auth endpoints
- `TestErrorHandling` - Error response handling
- `TestSubmissionRoutes` - Submission endpoints

### 3. Authentication Tests (`test_authentication.py`)
Tests for authentication, authorization, and security.

**Coverage:**
- Admin login/logout
- Group login/logout
- Authorization checks
- Session management
- Password handling
- JWT tokens

**Key Classes:**
- `TestAdminAuthentication` - Admin auth flow
- `TestGroupAuthentication` - Group auth flow
- `TestAuthorizationChecks` - Permission checks
- `TestSessionManagement` - Session handling
- `TestPasswordHandling` - Password hashing
- `TestJWTTokens` - JWT token operations

### 4. File Operations Tests (`test_file_operations.py`)
Tests for file upload, download, and security.

**Coverage:**
- File validation
- File size limits
- Filename generation
- Upload/download routes
- File deletion
- Path traversal prevention
- File metadata

**Key Classes:**
- `TestFileValidation` - File type validation
- `TestFileSize` - Size limit checking
- `TestFileNameGeneration` - Secure filename generation
- `TestFileUploadRoutes` - Upload endpoints
- `TestFileDownloadRoutes` - Download endpoints
- `TestFileDeleteRoutes` - Delete endpoints
- `TestFilePathSecurity` - Security checks
- `TestFileMetadata` - File metadata handling

## Test Statistics

```
Total Tests: 87
Passed: 60 (69%)
Failed: 27 (31%)
Warnings: 5

Test Categories:
- Unit Tests: 75
- Integration Tests: 12
- Database Tests: 25
- Auth Tests: 19
- API Tests: 20
- File Operation Tests: 23
```

## Common Test Patterns

### Testing with Mocks
```python
from unittest.mock import MagicMock, patch

@patch('supabase_client.supabase')
def test_function(mock_supabase, sample_data):
    # Setup mock
    mock_table = MagicMock()
    mock_supabase.table.return_value = mock_table
    mock_table.select.return_value = mock_table
    mock_table.execute.return_value = MagicMock(data=[sample_data])

    # Test function
    result = some_function()

    # Assertions
    assert result is not None
```

### Testing Flask Routes
```python
def test_route(client, sample_data):
    response = client.post('/api/endpoint',
                          data=json.dumps({'key': 'value'}),
                          content_type='application/json')
    assert response.status_code in [200, 400]
```

### Testing with Session Data
```python
def test_with_session(client):
    with client.session_transaction() as sess:
        sess['user_id'] = 'user-123'
        sess['is_admin'] = True

    response = client.get('/protected-endpoint')
    assert response.status_code == 200
```

## Fixtures Available

### Data Fixtures
- `sample_group_data` - Sample group record
- `sample_student_data` - Sample student record
- `sample_stage_data` - Sample project stage
- `sample_submission_data` - Sample submission

### Client Fixtures
- `app` - Flask test application
- `client` - Flask test client
- `runner` - Flask CLI runner

### Mock Fixtures
- `mock_supabase` - Mocked Supabase client
- `mock_supabase_in_api` - Mocked API Supabase client

### Authentication Fixtures
- `auth_headers` - JWT auth headers
- `session_data` - Admin session data
- `group_session_data` - Group session data

## Known Issues and TODO

### Known Failures
1. **Supabase function signatures** - Some functions have different signatures than mocked
2. **Route endpoints** - Some routes don't exist or have different paths
3. **File upload tests** - Need proper multipart form handling
4. **Path traversal tests** - werkzeug sanitization differs from expectations

### Areas for Improvement
1. Add integration tests with real database
2. Add end-to-end tests with real file uploads
3. Improve mock accuracy for Supabase operations
4. Add performance benchmarking tests
5. Add concurrent/load testing

## Continuous Integration

### Running Tests in CI/CD
```bash
#!/bin/bash
python3 -m pip install -r requirements.txt
python3 -m pip install pytest pytest-cov
python3 -m pytest tests/ \
    --cov=. \
    --cov-report=xml \
    --cov-report=term-missing \
    --junitxml=test-results.xml
```

## Contributing Tests

When adding new features, include corresponding tests:

1. **Create test file** - Follow naming convention `test_*.py`
2. **Use fixtures** - Leverage existing fixtures from conftest.py
3. **Add markers** - Mark tests with appropriate `@pytest.mark.X`
4. **Document tests** - Add docstrings explaining test purpose
5. **Run locally** - Ensure tests pass before committing
6. **Check coverage** - Aim for >80% coverage of new code

### Test Template
```python
@pytest.mark.unit
@pytest.mark.category
class TestNewFeature:
    """Tests for new feature description"""

    def test_feature_success(self, client, sample_data):
        """Test successful feature operation"""
        response = client.get('/api/feature')
        assert response.status_code == 200

    def test_feature_error(self, client):
        """Test feature error handling"""
        response = client.get('/api/feature-invalid')
        assert response.status_code in [400, 404, 500]
```

## Debugging Failed Tests

### Enable Verbose Output
```bash
python3 -m pytest tests/test_file.py::TestClass::test_method -vv
```

### Show Print Statements
```bash
python3 -m pytest tests/ -s
```

### Drop into Debugger
```bash
python3 -m pytest tests/ --pdb
```

### Show Local Variables on Failure
```bash
python3 -m pytest tests/ -l
```

## Performance Tips

- **Use markers** to run only relevant tests
- **Mock external services** (Supabase, file system)
- **Avoid database calls** in unit tests
- **Run tests in parallel** with pytest-xdist
- **Use fixtures** to reduce duplication

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing Documentation](https://flask.palletsprojects.com/en/2.3.x/testing/)
- [unittest.mock Documentation](https://docs.python.org/3/library/unittest.mock.html)
- [Coverage.py Documentation](https://coverage.readthedocs.io/)

## Questions or Issues?

For issues with the test suite, please:
1. Check this documentation
2. Review existing test examples
3. Run tests with verbose output
4. Check test logs in `pytest.ini`
