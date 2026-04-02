# GitHub Actions Secrets Configuration

The CI/CD pipeline requires the following secrets to be configured in your GitHub repository:

## Go to: Settings → Secrets and variables → Actions → New repository secret

### Required for Build & Test (None!)
✅ **No secrets required** for basic CI (test-backend, test-frontend jobs)
- Tests run automatically on every push/PR
- MongoDB is started via GitHub Actions service
- Frontend builds with mock environment variables

### Docker Hub (Required for Deploy)
- `DOCKER_USERNAME`: Your Docker Hub username
- `DOCKER_PASSWORD`: Your Docker Hub password or access token

### Deployment Servers (Required for Deploy)
- `BACKEND_HOST`: Backend server IP or hostname
- `FRONTEND_HOST`: Frontend server IP or hostname (can be same as backend)
- `SSH_USERNAME`: SSH username for deployment servers
- `SSH_PRIVATE_KEY`: SSH private key for authentication

### API URLs (Required for Smoke Tests)
- `BACKEND_URL`: Production backend URL (e.g., https://api.fuzzyprice.com)
- `FRONTEND_URL`: Production frontend URL (e.g., https://fuzzyprice.com)
- `TEST_API_KEY`: Valid API key for smoke tests

### Notifications (Optional)
- `SLACK_WEBHOOK_URL`: Slack webhook URL for deployment notifications

## Optional (for enhanced monitoring)
- `SENTRY_DSN`: Sentry project DSN for error tracking
- `SENTRY_AUTH_TOKEN`: Sentry authentication token for release tracking

## Testing the Pipeline

1. Push to main branch or create a pull request
2. Monitor workflow at: `https://github.com/YOUR_USERNAME/YOUR_REPO/actions`
3. Check Slack for deployment notifications

## Workflow Steps

1. ✅ **Test Backend** - Run pytest on fuzzy rules (37 tests)
2. ✅ **Test Frontend** - Lint and build React app
3. 🐳 **Build** - Create and push Docker images (main branch only)
4. 🚀 **Deploy Backend** - SSH deploy to production (main branch only)
5. 🚀 **Deploy Frontend** - SSH deploy to production (main branch only)
6. 🧪 **Smoke Test** - Verify deployment health (main branch only)
7. 📢 **Notify** - Send Slack alert (main branch only)

## Troubleshooting

### Backend Tests Failing
```bash
# Test locally first
cd backend
pip install -r requirements.txt pytest
pytest tests/test_fuzzy_rules.py -v
```

### Frontend Build Failing
```bash
# Test locally first
cd frontend
yarn install
CI=false yarn build
```

### Common Issues

**Issue**: "MongoDB connection failed"
- ✅ **Fixed**: GitHub Action now starts MongoDB service automatically

**Issue**: "REACT_APP_BACKEND_URL not defined"
- ✅ **Fixed**: CI/CD now creates .env file during build step

**Issue**: "Coverage upload failed"
- This is non-critical, workflow will continue

## Manual Deployment

To manually trigger deployment:
```bash
git push origin main
```

Or use GitHub Actions web UI:
- Go to Actions tab
- Select workflow
- Click "Run workflow"
