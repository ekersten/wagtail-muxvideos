---
name: Bug Report
about: Create a report to help us improve
title: '[BUG] '
labels: ['bug']
assignees: ''
---

## Bug Description
<!-- A clear and concise description of what the bug is -->

## Expected Behavior
<!-- A clear and concise description of what you expected to happen -->

## Actual Behavior
<!-- A clear and concise description of what actually happened -->

## Steps to Reproduce
<!-- Steps to reproduce the behavior -->

1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

## Environment Information

### Package Versions
- wagtail-muxvideos version:
- Wagtail version:
- Django version:
- Python version:

### System Information
- OS: [e.g. Ubuntu 20.04, macOS 12, Windows 10]
- Browser (if applicable): [e.g. Chrome 91, Firefox 89]

### Dependencies
<!-- Paste the output of `pip list` or `uv pip list` if relevant -->

```
# Paste output here
```

## Error Messages
<!-- If applicable, add any error messages or stack traces -->

```
# Paste error messages here
```

## Mux Configuration
<!-- Information about your Mux setup (remove sensitive information) -->

- Mux environment: [production/development]
- Authentication method: [API tokens/other]
- Asset types affected: [all/specific types]

## Additional Context
<!-- Add any other context about the problem here -->

### Screenshots
<!-- If applicable, add screenshots to help explain your problem -->

### Configuration Files
<!-- Share relevant configuration (remove sensitive data) -->

```python
# settings.py (relevant parts)
INSTALLED_APPS = [
    # ...
    'wagtail_muxvideos',
]

# Mux settings (remove actual credentials)
MUX_TOKEN_ID = 'your-token-id'
MUX_TOKEN_SECRET = 'your-token-secret'
```

### Code Snippets
<!-- If the issue is related to specific code usage -->

```python
# Your code that triggers the issue
```

## Possible Solution
<!-- If you have a suggestion for how to fix the bug -->

## Checklist
<!-- Please check all applicable items -->

- [ ] I have searched existing issues to ensure this is not a duplicate
- [ ] I have provided all relevant environment information
- [ ] I have included error messages and stack traces
- [ ] I have removed sensitive information (API keys, tokens, etc.)
- [ ] I can reproduce this issue consistently

## Priority
<!-- How critical is this issue for your use case? -->

- [ ] Critical (blocks core functionality)
- [ ] High (significant impact on functionality)
- [ ] Medium (moderate impact)
- [ ] Low (minor issue or enhancement)