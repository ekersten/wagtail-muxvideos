# Local Testing Guide

This guide explains how to test the `wagtail-muxvideos` package locally without installing it from PyPI. This is useful for development, testing changes, and validating the package before publishing.

## Prerequisites

- Python 3.8 or higher
- uv package manager (recommended) or pip
- Git
- A Mux account with API credentials (for integration tests)

## Understanding uv Commands

UV provides multiple interfaces for package management:

| Command Type | When to Use | Example |
|-------------|-------------|---------|
| `uv add` | Project-based dependency management | `uv add django` |
| `uv pip install` | Direct pip-like installation | `uv pip install django` |
| `uv run` | Run commands in managed environment | `uv run python script.py` |

**Key Differences:**
- `uv add`: Creates/updates `pyproject.toml`, manages project dependencies
- `uv pip install`: Direct installation like pip, doesn't update project files
- `uv run`: Execute commands in the managed environment

**For Package Testing:**
- ✅ **Use `uv pip install`**: When testing a package (doesn't modify project files)
- ✅ **Use `uv add`**: When developing a project that uses the package
- ✅ **Use `uv run`**: When you want uv to manage the Python environment automatically

**Short Answer**: You can use uv without any `pip` commands! Use `uv add` and `uv run` for pure uv workflow.

## Installation Methods

### Method 1: Using uv (Recommended)

UV is a fast Python package manager that provides excellent virtual environment management.

#### 1. Install uv

```bash
# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or using pip (if you have Python already)
pip install uv
```

#### 2. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/wagtail-muxvideos.git
cd wagtail-muxvideos

# Create virtual environment
uv venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install package in development mode with all dependencies
uv pip install -e ".[testing,dev]"
```

### Method 2: Using pip

```bash
# Clone the repository
git clone https://github.com/yourusername/wagtail-muxvideos.git
cd wagtail-muxvideos

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install package in development mode
pip install -e ".[testing,dev]"
```

## Local Package Testing (Without Publishing)

### Option A: Test Using uv with Local Package

The best way to test your local package without publishing is to use uv's ability to install from local paths:

```bash
# Navigate to your package directory
cd /path/to/wagtail-muxvideos

# Create a test environment
mkdir test_environment
cd test_environment

# Initialize a new virtual environment with uv
uv venv test_env

# Activate the virtual environment
# On macOS/Linux:
source test_env/bin/activate
# On Windows:
test_env\Scripts\activate

# Install your local package in development mode
uv pip install -e "/path/to/wagtail-muxvideos[testing]"

# Install Wagtail and Django
uv pip install "wagtail>=4.1" "django>=3.2"
```

### Option B: Test Using uv with Built Package

You can also test with a built package (without publishing):

```bash
# In your package directory
cd /path/to/wagtail-muxvideos

# Build the package with uv
uv build

# Create test environment
mkdir test_environment
cd test_environment
uv venv test_env
source test_env/bin/activate  # or test_env\Scripts\activate on Windows

# Install the built package locally
uv pip install "/path/to/wagtail-muxvideos/dist/wagtail_muxvideos-1.0.0-py3-none-any.whl"

# Install additional dependencies
uv pip install "wagtail>=4.1" "django>=3.2"
```

## Test Project Setup

### Option A: Create a New Wagtail Test Project

Create a proper Wagtail project to test the package:

```bash
# Ensure you're in your test environment with wagtail-muxvideos installed
# In your test_environment directory

# Install Wagtail if not already installed
uv pip install wagtail

# Create a new Wagtail project
wagtail start testsite
cd testsite

# Install your local package in this project
uv pip install -e "/path/to/wagtail-muxvideos"
```

#### Configure the Test Project

The generated Wagtail project will have most settings configured. You just need to add the Mux Videos app.

Edit `testsite/settings/base.py` and add to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    'home',
    'search',

    'wagtail.contrib.forms',
    'wagtail.contrib.redirects',
    'wagtail.embeds',
    'wagtail.sites',
    'wagtail.users',
    'wagtail.snippets',
    'wagtail.documents',
    'wagtail.images',
    'wagtail.search',
    'wagtail.admin',
    'wagtail',

    'modelcluster',
    'taggit',

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Add Mux Videos
    'wagtail_muxvideos',
]
```

Add Mux settings at the end of `testsite/settings/base.py`:

```python
# Mux configuration
MUX_TOKEN_ID = os.environ.get('MUX_TOKEN_ID', 'your-test-token-id')
MUX_TOKEN_SECRET = os.environ.get('MUX_TOKEN_SECRET', 'your-test-token-secret')
```

#### Setup Database and Admin

```bash
# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files (for production-like testing)
python manage.py collectstatic --noinput
```

### Option B: Using Pure uv Project Management (Advanced)

If you want to use uv's project management features (creates pyproject.toml):

```bash
# Create a new project directory
mkdir wagtail_mux_test
cd wagtail_mux_test

# Initialize a uv project
uv init --python 3.11

# Add dependencies (this creates/updates pyproject.toml)
uv add wagtail django

# Add your local package (for ongoing development)
uv add --editable "/path/to/wagtail-muxvideos"

# Create a Wagtail project using uv run
uv run wagtail start testsite
cd testsite

# Run commands through uv
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

**Note**: This approach creates a `pyproject.toml` file for dependency management, which is useful for ongoing development but not necessary for simple testing.

### Option C: Pure uv (No Project Management)

For simple testing without project management:

```bash
# Create and activate environment
uv venv test_env
source test_env/bin/activate

# Install dependencies directly
uv pip install wagtail django
uv pip install -e "/path/to/wagtail-muxvideos"

# Use regular Python commands
wagtail start testsite
cd testsite
python manage.py migrate
python manage.py runserver
```

### Option B: Use Existing Wagtail Project

If you have an existing Wagtail project:

```bash
# Navigate to your project
cd /path/to/your/wagtail/project

# Activate your project's virtual environment
source venv/bin/activate  # or your activation command

# Install wagtail-muxvideos in development mode
pip install -e /path/to/wagtail-muxvideos

# Add to INSTALLED_APPS in settings.py
INSTALLED_APPS = [
    # ... your existing apps
    'wagtail_muxvideos',
]

# Add Mux credentials to settings.py
MUX_TOKEN_ID = 'your-test-token-id'
MUX_TOKEN_SECRET = 'your-test-token-secret'

# Run migrations
python manage.py migrate wagtail_muxvideos
```

## Running Tests

### Unit Tests

Run the package's test suite:

```bash
# Navigate to package directory
cd /path/to/wagtail-muxvideos

# Run all tests
pytest

# Run with coverage
pytest --cov=wagtail_muxvideos --cov-report=html

# Run specific test file
pytest tests/test_models.py

# Run specific test
pytest tests/test_models.py::MuxAssetTestCase::test_asset_creation

# Run tests with verbose output
pytest -v

# Run tests and stop on first failure
pytest -x
```

### Integration Tests with Mux API

For testing actual API integration (requires real Mux credentials):

```bash
# Set environment variables
export MUX_TOKEN_ID="your-real-token-id"
export MUX_TOKEN_SECRET="your-real-token-secret"

# Run integration tests
pytest tests/test_integration.py -v

# Skip slow tests during development
pytest -m "not slow"
```

### Testing with Different Python/Django Versions

Using tox (if configured):

```bash
# Install tox
pip install tox

# Run tests across all environments
tox

# Run tests for specific environment
tox -e py311-django42-wagtail52
```

## Testing Built Package Locally (Recommended Workflow)

This section shows the complete workflow for testing your package as if it were installed from PyPI, but without actually publishing it.

### Step 1: Build the Package

```bash
# In your wagtail-muxvideos directory
cd /path/to/wagtail-muxvideos

# Ensure you have build tools
uv pip install build

# Build both wheel and source distribution
uv run python -m build

# Check the built packages
ls dist/
# Should show files like:
# wagtail_muxvideos-1.0.0-py3-none-any.whl
# wagtail_muxvideos-1.0.0.tar.gz
```

### Step 2: Create Clean Test Environment

```bash
# Create a completely separate directory for testing
mkdir ~/test_wagtail_muxvideos
cd ~/test_wagtail_muxvideos

# Create virtual environment with uv
uv venv clean_test_env

# Activate the environment
source clean_test_env/bin/activate  # Linux/macOS
# OR
clean_test_env\Scripts\activate  # Windows
```

### Step 3: Install from Built Package

```bash
# Install the wheel file you just built
uv pip install "/path/to/wagtail-muxvideos/dist/wagtail_muxvideos-1.0.0-py3-none-any.whl"

# Install Wagtail and other dependencies
uv pip install "wagtail>=4.1" "django>=3.2"

# Verify installation
uv pip list | grep wagtail
# Should show both wagtail and wagtail-muxvideos
```

### Step 4: Create Test Wagtail Project

```bash
# Create a new Wagtail project (this tests the package like a real user would)
wagtail start testsite
cd testsite

# Configure the project (see configuration section above)
```

### Step 5: Test Package Functionality

```bash
# Test that the package can be imported
python -c "import wagtail_muxvideos; print('✓ Package imports successfully')"

# Test that models can be imported
python -c "from wagtail_muxvideos.models import MuxAsset; print('✓ Models import successfully')"

# Run the Wagtail project to test admin integration
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Step 6: Version Testing Workflow

For testing different versions or iterating on changes:

```bash
# After making changes to your package:

# 1. Update version in pyproject.toml
# version = "1.0.1"

# 2. Rebuild the package
cd /path/to/wagtail-muxvideos
uv run python -m build

# 3. Reinstall in test environment
cd ~/test_wagtail_muxvideos
source clean_test_env/bin/activate

# Force reinstall with new version
uv pip install --force-reinstall "/path/to/wagtail-muxvideos/dist/wagtail_muxvideos-1.0.1-py3-none-any.whl"

# 4. Test the changes
cd testsite
python manage.py runserver
```

## Manual Testing in Admin

### 1. Start Development Server

```bash
python manage.py runserver
```

### 2. Access Admin Interface

1. Go to `http://127.0.0.1:8000/cms/`
2. Log in with your superuser credentials
3. Look for "Mux Videos" in the sidebar (should have a video icon)

### 3. Test Asset Creation

1. Click **Mux Videos** → **Assets** → **Add Asset**
2. Fill in the form:
   - **Title**: "Test Video"
   - **Description**: "Testing the package"
   - **Input URL**: Use a test video URL (see [Test Resources](#test-resources))
   - Configure other settings as needed
3. Click **Save**
4. Check that the asset appears in the list with "waiting" or "preparing" status

### 4. Test Direct Uploads

1. Go to **Mux Videos** → **Direct Uploads** → **Create Direct Upload**
2. Set timeout and CORS origin
3. Note the upload URL provided
4. Use the upload URL to test file uploads

### 5. Test Sync Functionality

1. Find an asset in "preparing" status
2. Click on the asset to view details
3. Click **Sync with Mux** to update status
4. Verify data is updated correctly

## Test Resources

### Sample Video URLs

For testing purposes, you can use these publicly available test videos:

```
# Small MP4 files
https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4
https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4

# Different formats
https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4
https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4
```

### Mock API Responses

For development without hitting the real API, use the provided mock responses:

```python
# In your test settings
TESTING = True

# The package will use mock responses when TESTING=True
```

## Testing Method Comparison

| Method | Use Case | Pros | Cons |
|--------|----------|------|------|
| **Built Package Testing** | Final validation before publishing | • Tests real user experience<br>• Catches packaging issues<br>• Clean environment | • Slower iteration<br>• Requires rebuild for changes |
| **Editable Install (`-e`)** | Active development | • Fast iteration<br>• No rebuild needed<br>• Real-time changes | • May miss packaging issues<br>• Not like real user install |
| **Direct Import** | Quick testing of specific functions | • Very fast<br>• Good for unit testing | • Doesn't test integration<br>• Doesn't test admin interface |

**Recommendation**: Use editable install for development, built package testing before releases.

## Development Workflow with uv

### 1. Development Setup

```bash
# Clone and setup for development
git clone https://github.com/ekersten/wagtail-muxvideos.git
cd wagtail-muxvideos

# Create development environment
uv venv dev_env
source dev_env/bin/activate

# Install in development mode with all extras
uv pip install -e ".[testing,dev]"

# Verify development setup
pytest --version
black --version
```

### 2. Making Changes and Testing

```bash
# Make your changes to the code
# wagtail_muxvideos/models.py, views.py, etc.

# Run tests to verify changes
pytest tests/

# Run specific test file
pytest tests/test_models.py -v

# Test code formatting
black --check wagtail_muxvideos tests
isort --check-only wagtail_muxvideos tests
flake8 wagtail_muxvideos tests
```

### 3. Testing in Wagtail Project

```bash
# If you have a test project set up, just restart the server
# Your changes will be reflected immediately due to -e install

cd /path/to/your/test/project
python manage.py runserver

# Or run specific management commands to test
python manage.py shell
>>> from wagtail_muxvideos.models import MuxAsset
>>> # Test your changes interactively
```

### 4. Integration Testing Workflow

```bash
# 1. Run unit tests
pytest

# 2. Test in development Wagtail project
python manage.py runserver  # Test admin interface

# 3. Build and test package (before committing)
uv run python -m build

# 4. Test built package in clean environment
cd ~/test_wagtail_muxvideos
source clean_test_env/bin/activate
uv pip install --force-reinstall "/path/to/wagtail-muxvideos/dist/wagtail_muxvideos-*.whl"

# 5. Test the installed package
cd testsite
python manage.py runserver
```

### 2. Code Quality Checks

```bash
# Format code
black wagtail_muxvideos tests

# Sort imports
isort wagtail_muxvideos tests

# Check for issues
flake8 wagtail_muxvideos tests

# Type checking (if you have mypy installed)
mypy wagtail_muxvideos
```

### 3. Testing Package Build

```bash
# Build package
python -m build

# Check package
twine check dist/*

# Test installation from built package
pip install dist/wagtail_muxvideos-*.whl --force-reinstall
```

## Environment Variables

### Required for API Testing

```bash
export MUX_TOKEN_ID="your-mux-token-id"
export MUX_TOKEN_SECRET="your-mux-token-secret"
```

### Optional for Development

```bash
# Enable debug logging
export DJANGO_LOG_LEVEL="DEBUG"

# Disable API calls (use mocks)
export WAGTAIL_MUXVIDEOS_TESTING="true"

# Custom API base URL (for testing)
export MUX_API_BASE_URL="https://api.mux.com"
```

## Troubleshooting

### Common Issues

#### 1. Import Errors

```
ModuleNotFoundError: No module named 'wagtail_muxvideos'
```

**Solution**: Ensure package is installed in development mode:
```bash
pip install -e .
```

#### 2. Migration Issues

```
django.db.utils.ProgrammingError: relation "wagtail_muxvideos_muxasset" does not exist
```

**Solution**: Run migrations:
```bash
python manage.py migrate wagtail_muxvideos
```

#### 3. Missing Static Files

```
Static files not loading in admin
```

**Solution**: Collect static files:
```bash
python manage.py collectstatic
```

#### 4. API Authentication Errors

```
MuxAPIError: Mux token ID and secret are required
```

**Solution**: Set environment variables or Django settings:
```bash
export MUX_TOKEN_ID="your-token-id"
export MUX_TOKEN_SECRET="your-token-secret"
```

#### 5. Permission Errors

```
PermissionError: [Errno 13] Permission denied
```

**Solution**: Check virtual environment activation and file permissions.

### Debug Mode

Enable debug output:

```python
# In your Django settings
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'wagtail_muxvideos': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
```

### Performance Testing

Test with large files:

```bash
# Generate test video file
ffmpeg -f lavfi -i testsrc=duration=10:size=1920x1080:rate=30 -c:v libx264 test_large.mp4

# Upload via admin interface
# Monitor memory usage and processing time
```

## CI/CD Testing

Test the GitHub Actions workflow locally:

```bash
# Install act (GitHub Actions local runner)
# https://github.com/nektos/act

# Run test workflow
act -j test

# Run specific job
act -j lint
```

## Next Steps

After successful local testing:

1. **Commit Changes**: Commit your changes to Git
2. **Create Pull Request**: If contributing to the project
3. **Run CI Tests**: Ensure all CI tests pass
4. **Deploy to Test PyPI**: Test in a real PyPI-like environment
5. **Create Release**: Follow the publishing workflow

## Advanced Local Testing Scenarios

### Testing Package Distribution

Test different package formats to ensure compatibility:

```bash
# Test wheel installation
uv pip install dist/wagtail_muxvideos-1.0.0-py3-none-any.whl

# Test source distribution installation
uv pip install dist/wagtail_muxvideos-1.0.0.tar.gz

# Test with different Python versions (if you have them)
uv venv test_py38 --python 3.8
uv venv test_py311 --python 3.11
uv venv test_py312 --python 3.12
```

### Testing Package Metadata

Verify package metadata is correct:

```bash
# Build and check package metadata
uv run python -m build
uv run twine check dist/*

# Install and verify metadata
uv pip install dist/wagtail_muxvideos-*.whl
python -c "
import wagtail_muxvideos
print(f'Version: {wagtail_muxvideos.__version__}')
print(f'Package: {wagtail_muxvideos.__file__}')
"

# Check installed files
uv pip show -f wagtail-muxvideos
```

### Testing Different Wagtail/Django Combinations

```bash
# Test with different Wagtail versions
uv venv test_wagtail41
source test_wagtail41/bin/activate
uv pip install "wagtail~=4.1.0" "django~=3.2.0"
uv pip install dist/wagtail_muxvideos-*.whl

# Test with newer versions
uv venv test_wagtail52
source test_wagtail52/bin/activate
uv pip install "wagtail~=5.2.0" "django~=4.2.0"
uv pip install dist/wagtail_muxvideos-*.whl
```

### Testing Import and Basic Functionality

Quick smoke tests without full Wagtail setup:

```bash
# Test basic imports
python -c "
import wagtail_muxvideos
from wagtail_muxvideos.models import MuxAsset
from wagtail_muxvideos.client import MuxClient
print('✓ All imports successful')
"

# Test client initialization (without real credentials)
python -c "
import os
os.environ['MUX_TOKEN_ID'] = 'test'
os.environ['MUX_TOKEN_SECRET'] = 'test'
from wagtail_muxvideos.client import get_mux_client
client = get_mux_client()
print('✓ Client initialization successful')
"
```

### Testing Installation Edge Cases

```bash
# Test installation with minimal dependencies
uv venv minimal_test
source minimal_test/bin/activate
uv pip install --no-deps dist/wagtail_muxvideos-*.whl
# Should fail with missing dependencies - this is expected

# Test installation with exact dependencies
uv pip install dist/wagtail_muxvideos-*.whl
# Should install all required dependencies

# Test upgrade scenario
uv pip install dist/wagtail_muxvideos-1.0.0-*.whl
uv pip install --force-reinstall dist/wagtail_muxvideos-1.0.1-*.whl
```

### Automated Local Testing Script

Create a script to automate the testing process:

```bash
# create_test_script.sh
cat > test_local_package.sh << 'EOF'
#!/bin/bash
set -e

PACKAGE_DIR="$1"
if [ -z "$PACKAGE_DIR" ]; then
    echo "Usage: $0 /path/to/wagtail-muxvideos"
    exit 1
fi

echo "🔧 Building package..."
cd "$PACKAGE_DIR"
uv run python -m build

echo "🧹 Creating clean test environment..."
TEST_DIR="/tmp/wagtail_mux_test_$(date +%s)"
mkdir -p "$TEST_DIR"
cd "$TEST_DIR"

uv venv test_env
source test_env/bin/activate

echo "📦 Installing built package..."
WHEEL=$(ls "$PACKAGE_DIR"/dist/*.whl | tail -1)
uv pip install "$WHEEL"
uv pip install "wagtail>=4.1"

echo "🏗️ Creating test Wagtail project..."
wagtail start testsite
cd testsite

echo "⚙️ Configuring project..."
cat >> testsite/settings/base.py << SETTINGS

# Mux Videos Configuration
INSTALLED_APPS += ['wagtail_muxvideos']
MUX_TOKEN_ID = 'test-token-id'
MUX_TOKEN_SECRET = 'test-token-secret'
SETTINGS

echo "🗄️ Setting up database..."
python manage.py migrate --run-syncdb

echo "✅ Testing import..."
python -c "
import wagtail_muxvideos
from wagtail_muxvideos.models import MuxAsset
print('✓ Package installed and imports successfully')
print(f'✓ Version: {wagtail_muxvideos.__version__}')
"

echo "🎉 Test completed successfully!"
echo "📁 Test project created at: $TEST_DIR/testsite"
echo "🚀 To run the server: cd $TEST_DIR/testsite && python manage.py runserver"
EOF

chmod +x test_local_package.sh
```

Use the script:

```bash
# Run the automated test
./test_local_package.sh /path/to/wagtail-muxvideos
```

## Additional Resources

- [Django Testing Documentation](https://docs.djangoproject.com/en/stable/topics/testing/)
- [Wagtail Testing Documentation](https://docs.wagtail.org/en/stable/topics/testing.html)
- [Pytest Documentation](https://docs.pytest.org/)
- [UV Documentation](https://docs.astral.sh/uv/)
- [Mux API Documentation](https://docs.mux.com/)
- [Python Packaging Guide](https://packaging.python.org/guides/distributing-packages-using-setuptools/)
- [Testing Python Packages](https://python-packaging-tutorial.readthedocs.io/en/latest/)