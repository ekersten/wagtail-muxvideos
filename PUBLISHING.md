# Publishing Workflow Documentation

This document describes the automated publishing workflow for the `wagtail-muxvideos` package to PyPI using GitHub Actions and uv for package management.

## Overview

The publishing workflow is designed to:
- Automatically test the package across multiple Python, Django, and Wagtail versions
- Lint and format code using black, isort, and flake8
- Build the package using modern Python packaging tools
- Publish to Test PyPI for testing
- Publish to PyPI for production releases
- Create GitHub releases automatically

## Workflow Files

### 1. Test Workflow (`.github/workflows/test.yml`)

Runs on every push and pull request to `main` and `develop` branches.

**Features:**
- Tests across Python 3.8-3.12
- Tests across Django 3.2-5.0
- Tests across Wagtail 4.1-5.2
- Excludes incompatible version combinations
- Uses uv for fast dependency installation
- Generates coverage reports
- Uploads coverage to Codecov

**Matrix Strategy:**
```yaml
strategy:
  matrix:
    python-version: ["3.8", "3.9", "3.10", "3.11", "3.12"]
    django-version: ["3.2", "4.1", "4.2", "5.0"]
    wagtail-version: ["4.1", "4.2", "5.0", "5.1", "5.2"]
```

### 2. Publish Workflow (`.github/workflows/publish.yml`)

Handles package building and publishing to PyPI.

**Triggers:**
- **Automatic**: When a GitHub release is published
- **Manual**: Via workflow dispatch with environment selection

**Jobs:**
1. **Test**: Same as test workflow
2. **Lint**: Code quality checks
3. **Build**: Package building
4. **Publish to Test PyPI**: For testing
5. **Publish to PyPI**: For production
6. **Create GitHub Release**: Automatic release creation

## Setup Instructions

### 1. Repository Secrets

Configure the following secrets in your GitHub repository:

#### For PyPI Publishing (using Trusted Publishers - Recommended)

1. Go to [PyPI Trusted Publishers](https://pypi.org/manage/account/publishing/)
2. Add a new trusted publisher:
   - **Owner**: `yourusername`
   - **Repository**: `wagtail-muxvideos`
   - **Workflow**: `publish.yml`
   - **Environment**: `pypi`

3. Repeat for Test PyPI at [Test PyPI Trusted Publishers](https://test.pypi.org/manage/account/publishing/)

#### Alternative: API Tokens (Legacy)

If you can't use trusted publishers, add these secrets:

```
PYPI_API_TOKEN=your-pypi-api-token
TEST_PYPI_API_TOKEN=your-test-pypi-api-token
```

### 2. GitHub Environments

Create environments in your repository settings:

1. **testpypi**
   - Protection rules: None (for testing)
   - Secrets: None (uses trusted publisher)

2. **pypi**
   - Protection rules: Required reviewers (recommended)
   - Secrets: None (uses trusted publisher)

### 3. Codecov Integration (Optional)

1. Sign up at [Codecov](https://codecov.io/)
2. Connect your GitHub repository
3. Add `CODECOV_TOKEN` secret (if repository is private)

## Publishing Process

### Development Releases (Test PyPI)

For testing releases before publishing to production:

1. **Manual Trigger**:
   ```bash
   # Go to GitHub Actions → Publish to PyPI → Run workflow
   # Select "testpypi" environment
   ```

2. **Test Installation**:
   ```bash
   pip install --index-url https://test.pypi.org/simple/ wagtail-muxvideos
   ```

### Production Releases

#### Method 1: GitHub Release (Recommended)

1. **Prepare Release**:
   ```bash
   # Update version in pyproject.toml
   version = "1.0.1"

   # Update CHANGELOG.md
   # Commit changes
   git add pyproject.toml CHANGELOG.md
   git commit -m "Bump version to 1.0.1"
   git push origin main
   ```

2. **Create GitHub Release**:
   - Go to GitHub → Releases → Create a new release
   - Tag: `v1.0.1`
   - Title: `Release v1.0.1`
   - Description: Copy from CHANGELOG.md
   - Click "Publish release"

3. **Automatic Process**:
   - GitHub Actions will automatically trigger
   - Package will be built and tested
   - Published to PyPI
   - Available on PyPI within minutes

#### Method 2: Manual Workflow Dispatch

1. **Trigger Workflow**:
   - Go to GitHub Actions → Publish to PyPI
   - Click "Run workflow"
   - Select "pypi" environment
   - Click "Run workflow"

2. **Optional: Create Release**:
   - The workflow can automatically create a GitHub release
   - Requires `contents: write` permission

## Version Management

### Semantic Versioning

Follow [Semantic Versioning](https://semver.org/):

- **MAJOR**: Incompatible API changes
- **MINOR**: Backward-compatible functionality additions
- **PATCH**: Backward-compatible bug fixes

Examples:
- `1.0.0`: Initial stable release
- `1.1.0`: New features added
- `1.1.1`: Bug fixes
- `2.0.0`: Breaking changes

### Version Bumping

1. **Update pyproject.toml**:
   ```toml
   [project]
   version = "1.1.0"
   ```

2. **Update wagtail_muxvideos/__init__.py**:
   ```python
   __version__ = "1.1.0"
   ```

3. **Update CHANGELOG.md**:
   ```markdown
   ## [1.1.0] - 2024-01-15

   ### Added
   - New feature description

   ### Fixed
   - Bug fix description
   ```

### Pre-release Versions

For alpha, beta, or release candidate versions:

```toml
version = "1.1.0a1"  # Alpha
version = "1.1.0b1"  # Beta
version = "1.1.0rc1" # Release candidate
```

## Package Building

### Using uv (Recommended)

The workflow uses uv for fast and reliable package building:

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Build package
uv pip install build
uv run python -m build
```

### Local Testing

Test the package locally before publishing:

```bash
# Build package
uv run python -m build

# Check package
uv run twine check dist/*

# Upload to Test PyPI
uv run twine upload --repository testpypi dist/*

# Test installation
pip install --index-url https://test.pypi.org/simple/ wagtail-muxvideos
```

## Troubleshooting

### Common Issues

#### 1. Test Failures

**Problem**: Tests fail in CI but pass locally

**Solutions**:
- Check version compatibility matrix
- Ensure all dependencies are properly specified
- Check for environment-specific issues

#### 2. Build Failures

**Problem**: Package build fails

**Solutions**:
- Verify `pyproject.toml` syntax
- Check that all files are included in the package
- Ensure version string is valid

#### 3. Publishing Failures

**Problem**: Upload to PyPI fails

**Solutions**:
- Check PyPI credentials/trusted publisher setup
- Verify version number (can't republish same version)
- Check package name availability

#### 4. Version Conflicts

**Problem**: Version already exists on PyPI

**Solutions**:
- Bump version number
- Use post-release versions: `1.0.0.post1`
- Delete and re-create Git tags if needed

### Debug Commands

```bash
# Check package metadata
uv run python -m build --wheel
unzip -l dist/*.whl

# Validate package
uv run python setup.py check --metadata --strict

# Check for common issues
uv run twine check dist/*

# Test installation from built package
pip install dist/*.whl
```

## Security Considerations

### Trusted Publishers vs API Tokens

**Trusted Publishers** (Recommended):
- More secure (no long-lived tokens)
- Tied to specific repository and workflow
- Automatically rotated
- Required for new PyPI projects

**API Tokens** (Legacy):
- Long-lived credentials
- Higher risk if compromised
- Manual rotation required
- Being phased out

### Best Practices

1. **Use Trusted Publishers**: Always prefer trusted publishers over API tokens
2. **Environment Protection**: Use GitHub environment protection rules
3. **Minimal Permissions**: Grant minimal required permissions
4. **Audit Logs**: Regularly review GitHub Actions logs
5. **Secret Rotation**: Rotate any API tokens regularly

## Monitoring and Maintenance

### Package Statistics

Monitor your package usage:
- [PyPI Statistics](https://pypistats.org/packages/wagtail-muxvideos)
- [GitHub Insights](https://github.com/yourusername/wagtail-muxvideos/pulse)

### Dependency Updates

Regularly update dependencies:

```bash
# Check for updates
uv pip list --outdated

# Update development dependencies
uv pip install --upgrade black isort flake8 pytest

# Update package dependencies
# Review and update pyproject.toml
```

### Automated Maintenance

Consider setting up:
- **Dependabot**: Automated dependency updates
- **CodeQL**: Security analysis
- **Renovate**: Alternative to Dependabot

## Rollback Procedures

### If Bad Release is Published

1. **Immediate Action**:
   ```bash
   # Yank the problematic version (makes it unavailable for new installs)
   twine upload --repository pypi --yank "reason for yanking" dist/wagtail-muxvideos-1.0.1.tar.gz
   ```

2. **Fix and Re-release**:
   ```bash
   # Fix the issue
   # Bump version (e.g., 1.0.1 → 1.0.2)
   # Follow normal release process
   ```

3. **Communication**:
   - Update GitHub release notes
   - Announce on relevant channels
   - Document the issue in CHANGELOG.md

### Version Rollback

PyPI doesn't allow deleting versions, but you can:

1. **Yank problematic versions**
2. **Release fixed version**
3. **Update documentation to recommend latest version**

## References

- [PyPI Trusted Publishers](https://docs.pypi.org/trusted-publishers/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [UV Documentation](https://docs.astral.sh/uv/)
- [Python Packaging Guide](https://packaging.python.org/)
- [Semantic Versioning](https://semver.org/)