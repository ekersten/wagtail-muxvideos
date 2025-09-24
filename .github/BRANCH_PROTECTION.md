# Branch Protection Setup

This document outlines the recommended branch protection rules for the `wagtail-muxvideos` repository to ensure code quality and proper review processes.

## Repository Settings

### Branch Protection Rules for `main` branch

#### 1. Basic Protection
- ✅ **Require a pull request before merging**
- ✅ **Require approvals**: 1 approval minimum
- ✅ **Dismiss stale pull request approvals when new commits are pushed**
- ✅ **Require review from code owners** (if CODEOWNERS file exists)

#### 2. Status Checks
- ✅ **Require status checks to pass before merging**
- ✅ **Require branches to be up to date before merging**

**Required status checks:**
- `test (3.8, 3.2, 4.1)` - Test with Python 3.8, Django 3.2, Wagtail 4.1 (minimum supported)
- `test (3.9, 4.1, 4.2)` - Test with Python 3.9, Django 4.1, Wagtail 4.2
- `test (3.10, 4.2, 5.0)` - Test with Python 3.10, Django 4.2, Wagtail 5.0
- `test (3.11, 4.2, 5.2)` - Test with Python 3.11, Django 4.2, Wagtail 5.2 (recommended)
- `test (3.12, 5.0, 5.2)` - Test with Python 3.12, Django 5.0, Wagtail 5.2 (latest)
- `lint` - Code quality and formatting checks

#### 3. Additional Restrictions
- ✅ **Restrict pushes that create files**
- ✅ **Require linear history** (optional, for cleaner git history)
- ✅ **Include administrators** - Enforce rules for repository administrators
- ✅ **Allow force pushes**: ❌ Disabled
- ✅ **Allow deletions**: ❌ Disabled

## GitHub CLI Setup Commands

If you have the GitHub CLI installed, you can set up branch protection with these commands:

```bash
# Enable branch protection for main branch
gh api repos/:owner/:repo/branches/main/protection \
  --method PUT \
  --input - << 'EOF'
{
  "required_status_checks": {
    "strict": true,
    "contexts": [
      "test (3.8, 3.2, 4.1)",
      "test (3.9, 4.1, 4.2)",
      "test (3.10, 4.2, 5.0)",
      "test (3.11, 4.2, 5.2)",
      "test (3.12, 5.0, 5.2)",
      "lint"
    ]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "dismiss_stale_reviews": true,
    "require_code_owner_reviews": false
  },
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_linear_history": false
}
EOF
```

## Manual Setup via GitHub Web Interface

### Step 1: Navigate to Branch Protection
1. Go to your repository on GitHub: https://github.com/ekersten/wagtail-muxvideos
2. Click **Settings** tab
3. Click **Branches** in the left sidebar
4. Click **Add rule** next to "Branch protection rules"

### Step 2: Configure Rule
1. **Branch name pattern**: `main`
2. **Protect matching branches**: ✅ Checked

### Step 3: Pull Request Settings
- ✅ **Require a pull request before merging**
- **Required number of approvals before merging**: `1`
- ✅ **Dismiss stale pull request approvals when new commits are pushed**
- ✅ **Require review from code owners** (optional)

### Step 4: Status Check Settings
- ✅ **Require status checks to pass before merging**
- ✅ **Require branches to be up to date before merging**

**Search and add these status checks:**
- `test (3.8, 3.2, 4.1)`
- `test (3.9, 4.1, 4.2)`
- `test (3.10, 4.2, 5.0)`
- `test (3.11, 4.2, 5.2)`
- `test (3.12, 5.0, 5.2)`
- `lint`

### Step 5: Additional Settings
- ✅ **Restrict pushes that create files**
- ✅ **Require linear history** (optional)
- ✅ **Include administrators**
- ❌ **Allow force pushes** (disabled)
- ❌ **Allow deletions** (disabled)

### Step 6: Save
Click **Create** to save the branch protection rule.

## CODEOWNERS File (Optional)

Create a `.github/CODEOWNERS` file to automatically request reviews from specific people:

```
# Global code owners
* @ekersten

# Documentation
*.md @ekersten @doc-reviewer

# GitHub workflows
.github/ @ekersten @devops-team

# Core package code
wagtail_muxvideos/ @ekersten @core-team

# Tests
tests/ @ekersten @qa-team

# Package configuration
pyproject.toml @ekersten @release-team
```

## Status Check Configuration

### Required Status Checks Explanation

The branch protection requires these status checks to pass:

1. **test (Python X, Django Y, Wagtail Z)**: Runs the full test suite across different version combinations
2. **lint**: Ensures code formatting and quality standards

### Adding New Status Checks

When you add new checks to `.github/workflows/test.yml`, update the branch protection:

1. Go to **Settings** → **Branches** → **Edit** the main branch rule
2. Scroll to **Require status checks to pass before merging**
3. Search for and add the new status check names
4. Click **Save changes**

## Development Workflow

With branch protection enabled, the development workflow becomes:

### 1. Create Feature Branch
```bash
git checkout main
git pull origin main
git checkout -b feature/new-feature
```

### 2. Make Changes and Test
```bash
# Make your changes
git add .
git commit -m "Add new feature"

# Test locally
pytest
black wagtail_muxvideos tests
isort wagtail_muxvideos tests
flake8 wagtail_muxvideos tests
```

### 3. Push and Create PR
```bash
git push origin feature/new-feature
# Create PR via GitHub web interface or gh CLI
gh pr create --title "Add new feature" --body "Description of changes"
```

### 4. Review Process
- GitHub Actions will automatically run tests and linting
- All status checks must pass (green checkmarks)
- At least 1 approval required from another contributor
- No merge conflicts with main branch

### 5. Merge
- Only merge when all requirements are met
- Use "Squash and merge" for cleaner history (recommended)
- Delete feature branch after merging

## Emergency Procedures

### Hotfix Process
For critical bug fixes that need immediate deployment:

1. **Create hotfix branch from main**:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b hotfix/critical-bug-fix
   ```

2. **Make minimal changes**:
   - Fix only the critical issue
   - Add tests for the fix
   - Update version number if needed

3. **Fast-track review**:
   - Create PR with "HOTFIX" in title
   - Request immediate review from maintainers
   - Ensure all status checks pass

4. **Emergency merge** (if needed):
   - Repository administrators can temporarily disable branch protection
   - Merge the hotfix
   - Re-enable branch protection immediately
   - Create follow-up PR to address any skipped processes

### Bypass Procedures
If branch protection needs to be temporarily bypassed:

1. **Document the reason** in an issue
2. **Get approval** from at least 2 maintainers
3. **Temporarily disable** specific protection rules
4. **Make necessary changes**
5. **Re-enable protection** immediately
6. **Create audit trail** with explanation

## Monitoring and Maintenance

### Regular Reviews
- **Monthly**: Review branch protection effectiveness
- **Quarterly**: Update required status checks if workflow changes
- **After incidents**: Adjust rules based on lessons learned

### Metrics to Track
- Number of direct pushes to main (should be 0)
- PR approval time
- Status check failure rates
- Number of protection bypasses

### Tool Integration
Consider integrating with:
- **Dependabot**: Automated dependency updates
- **CodeQL**: Security analysis
- **Renovate**: Alternative to Dependabot
- **Semantic Release**: Automated versioning

## Troubleshooting

### Common Issues

#### Status Check Not Found
**Problem**: GitHub can't find the required status check

**Solutions**:
1. Ensure the workflow has run at least once
2. Check status check names match exactly
3. Verify workflow triggers include pull requests

#### Protection Too Strict
**Problem**: Legitimate changes are blocked

**Solutions**:
1. Review and adjust required status checks
2. Consider allowing administrators to merge
3. Add bypass procedures for emergencies

#### Stale Reviews
**Problem**: Approved PRs become unapproved after new commits

**Solutions**:
1. Train team on small, focused commits
2. Consider disabling "dismiss stale reviews" for active development
3. Use draft PRs for work-in-progress

## Best Practices

### For Contributors
1. **Keep PRs small** and focused
2. **Write descriptive commit messages**
3. **Test locally** before pushing
4. **Respond promptly** to review feedback
5. **Keep branches up to date** with main

### For Maintainers
1. **Review promptly** to avoid blocking development
2. **Provide constructive feedback**
3. **Test complex changes** locally
4. **Maintain consistent standards**
5. **Document significant decisions**

### For Repository Owners
1. **Regularly review** protection settings
2. **Monitor** for protection bypasses
3. **Update** rules as project evolves
4. **Train team** on new processes
5. **Balance** security with development velocity

## Additional Security Measures

### Dependabot Configuration
Create `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    reviewers:
      - "yourusername"
    assignees:
      - "yourusername"
```

### Security Policy
Create `SECURITY.md` with vulnerability reporting procedures.

### Code Scanning
Enable GitHub's code scanning for automated security analysis.

## References

- [GitHub Branch Protection Documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/defining-the-mergeability-of-pull-requests/about-protected-branches)
- [GitHub Status Checks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/about-status-checks)
- [CODEOWNERS Documentation](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)