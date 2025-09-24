# Pull Request

## Description
<!-- Provide a brief description of the changes in this PR -->

## Type of Change
<!-- Mark the relevant option with an [x] -->

- [ ] 🐛 Bug fix (non-breaking change which fixes an issue)
- [ ] ✨ New feature (non-breaking change which adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] 📚 Documentation update
- [ ] 🧹 Code cleanup/refactoring
- [ ] ✅ Test improvements
- [ ] 🔧 CI/CD improvements

## Related Issues
<!-- Link to any related issues -->
Fixes #(issue number)
Closes #(issue number)
Related to #(issue number)

## Changes Made
<!-- List the specific changes made in this PR -->

-
-
-

## Testing
<!-- Describe the testing you've performed -->

### Test Coverage
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing performed
- [ ] Test coverage maintained/improved

### Test Environment
- Python version(s):
- Django version(s):
- Wagtail version(s):
- Browser testing (if applicable):

### Test Commands Run
```bash
# Add the commands you used to test your changes
pytest
black --check wagtail_muxvideos tests
isort --check-only wagtail_muxvideos tests
flake8 wagtail_muxvideos tests
```

## Mux API Testing
<!-- If your changes affect Mux API integration -->

- [ ] Tested with mock API responses
- [ ] Tested with real Mux API (if applicable)
- [ ] Error handling tested
- [ ] Rate limiting considered

## Documentation
<!-- Documentation changes -->

- [ ] README.md updated (if needed)
- [ ] CHANGELOG.md updated
- [ ] Docstrings added/updated
- [ ] Type hints added/updated
- [ ] Template documentation updated (if applicable)

## Admin Interface
<!-- If changes affect the Wagtail admin -->

- [ ] Admin interface tested
- [ ] Forms work correctly
- [ ] Validation messages are clear
- [ ] Responsive design maintained
- [ ] Accessibility considered

## Screenshots
<!-- Add screenshots if your changes affect the UI -->

### Before
<!-- Screenshot of the current state -->

### After
<!-- Screenshot of the new state -->

## Migration Safety
<!-- If this PR includes database migrations -->

- [ ] Migration is reversible
- [ ] Migration tested on sample data
- [ ] No data loss risk
- [ ] Migration performance considered
- [ ] Migration documented

## Security Considerations
<!-- Security-related considerations -->

- [ ] No sensitive data exposed in logs
- [ ] Input validation implemented
- [ ] Authentication/authorization checked
- [ ] No new security vulnerabilities introduced

## Performance Impact
<!-- Performance considerations -->

- [ ] No significant performance regression
- [ ] Database queries optimized (if applicable)
- [ ] API rate limiting considered
- [ ] Memory usage considered

## Breaking Changes
<!-- If this is a breaking change, describe what breaks and how to migrate -->

### What Breaks
<!-- Describe what functionality changes -->

### Migration Guide
<!-- Provide steps for users to migrate their code -->

```python
# Example of old code
old_way()

# Example of new code
new_way()
```

## Deployment Notes
<!-- Special instructions for deployment -->

- [ ] Requires settings changes
- [ ] Requires environment variable updates
- [ ] Requires database migration
- [ ] Requires static file collection
- [ ] Requires cache clearing

## Checklist
<!-- Ensure all items are completed before requesting review -->

- [ ] Code follows the project's style guidelines
- [ ] Self-review of the code performed
- [ ] Code is properly commented, particularly in hard-to-understand areas
- [ ] Tests have been added that prove the fix is effective or that the feature works
- [ ] New and existing unit tests pass locally
- [ ] Any dependent changes have been merged and published
- [ ] Documentation has been updated
- [ ] No merge conflicts
- [ ] PR title is descriptive and follows conventional commit format

## Reviewers
<!-- @ mention specific people you want to review this PR -->

@ekersten

## Additional Notes
<!-- Any additional information that would be helpful for reviewers -->

## Future Work
<!-- Related work that could be done in future PRs -->

-
-
-