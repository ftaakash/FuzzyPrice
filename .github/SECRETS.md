# GitHub Actions Secrets Configuration

The CI/CD pipeline requires the following secrets to be configured in your GitHub repository:

## Go to: Settings → Secrets and variables → Actions → New repository secret

### Docker Hub
- `DOCKER_USERNAME`: Your Docker Hub username
- `DOCKER_PASSWORD`: Your Docker Hub password or access token

### Deployment Servers
- `BACKEND_HOST`: Backend server IP or hostname
- `FRONTEND_HOST`: Frontend server IP or hostname (can be same as backend)
- `SSH_USERNAME`: SSH username for deployment servers
- `SSH_PRIVATE_KEY`: SSH private key for authentication

### API URLs
- `BACKEND_URL`: Production backend URL (e.g., https://api.fuzzyprice.com)
- `FRONTEND_URL`: Production frontend URL (e.g., https://fuzzyprice.com)
- `TEST_API_KEY`: Valid API key for smoke tests

### Notifications
- `SLACK_WEBHOOK_URL`: Slack webhook URL for deployment notifications

## Optional (for enhanced monitoring)
- `SENTRY_DSN`: Sentry project DSN for error tracking
- `SENTRY_AUTH_TOKEN`: Sentry authentication token for release tracking

## Testing the Pipeline

1. Push to main branch or create a pull request
2. Monitor workflow at: `https://github.com/YOUR_USERNAME/YOUR_REPO/actions`
3. Check Slack for deployment notifications

## Workflow Steps

1. **Test Backend** - Run pytest with coverage
2. **Test Frontend** - Lint and build
3. **Build** - Create and push Docker images
4. **Deploy Backend** - SSH deploy to production
5. **Deploy Frontend** - SSH deploy to production
6. **Smoke Test** - Verify deployment health
7. **Notify** - Send Slack alert

## Manual Deployment

To manually trigger deployment:
```bash
git push origin main
```

Or use GitHub Actions web UI:
- Go to Actions tab
- Select workflow
- Click "Run workflow"
