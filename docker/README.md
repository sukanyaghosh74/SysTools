# SysTools Docker Configuration

This directory contains Docker configuration files for SysTools, providing containerized deployment options for different use cases.

## Files

- `Dockerfile.dev` - Development environment with debugging tools
- `Dockerfile.test` - Testing environment for CI/CD
- `entrypoint.sh` - Docker entrypoint script with environment setup

## Quick Start

### Production Image

```bash
# Build the production image
docker build -t systools:latest .

# Run basic command
docker run --rm systools --help

# Run with system access (for sys-info, disk-usage)
docker run --rm -v /proc:/proc:ro -v /sys:/sys:ro systools sys-info

# Run with log access
docker run --rm -v /var/log:/var/log:ro systools log-parse /var/log/syslog --level ERROR
```

### Development Environment

```bash
# Build development image
docker build -f docker/Dockerfile.dev -t systools:dev .

# Run development container with live code mounting
docker run -it --rm -v $(pwd):/app systools:dev bash
```

### Testing Environment

```bash
# Build test image
docker build -f docker/Dockerfile.test -t systools:test .

# Run tests
docker run --rm systools:test

# Run with coverage
docker run --rm -v $(pwd)/coverage:/app/test-results systools:test
```

## Docker Compose

Use the provided `docker-compose.yml` for easier management:

```bash
# Run basic container
docker-compose up systools

# Run development environment
docker-compose --profile dev up systools-dev

# Run tests
docker-compose --profile test up systools-test

# Run shell tests
docker-compose --profile shell-test up systools-shell-test
```

## Volume Mounts

### System Information Commands

For `sys-info` and `disk-usage` commands, mount system directories:

```bash
docker run --rm \
  -v /proc:/proc:ro \
  -v /sys:/sys:ro \
  -v /etc:/etc:ro \
  systools sys-info --verbose
```

### Log Analysis

For log parsing commands, mount log directories:

```bash
docker run --rm \
  -v /var/log:/var/log:ro \
  systools log-parse /var/log/syslog --level ERROR
```

### File System Analysis

For file system analysis, mount target directories:

```bash
docker run --rm \
  -v /home:/home:ro \
  systools find-text "error" /home --include "*.log"
```

## Security Considerations

The Docker images are configured with security best practices:

- Non-root user execution
- Read-only volume mounts where possible
- Minimal base image
- No unnecessary privileges
- Resource limits

## Environment Variables

- `PYTHONUNBUFFERED=1` - Ensure Python output is not buffered
- `PYTHONDONTWRITEBYTECODE=1` - Prevent Python from writing .pyc files
- `TZ=UTC` - Set timezone to UTC
- `VERBOSE=true` - Enable verbose output
- `HEALTH_CHECK=true` - Run health check on startup

## Health Checks

The container includes health checks:

```bash
# Check container health
docker inspect --format='{{.State.Health.Status}}' <container_id>

# Manual health check
docker run --rm systools health-check
```

## Troubleshooting

### Permission Issues

If you encounter permission issues with mounted volumes:

```bash
# Run with proper user mapping
docker run --rm --user $(id -u):$(id -g) systools <command>
```

### Missing System Information

Ensure system directories are properly mounted:

```bash
docker run --rm \
  -v /proc:/proc:ro \
  -v /sys:/sys:ro \
  -v /etc:/etc:ro \
  --privileged \
  systools sys-info
```

### Build Issues

If the build fails, check:

1. Docker version compatibility
2. Available disk space
3. Network connectivity for package downloads

## Customization

### Custom Entrypoint

You can override the entrypoint for custom behavior:

```bash
docker run --rm --entrypoint /bin/bash systools
```

### Custom Environment

Set custom environment variables:

```bash
docker run --rm -e VERBOSE=true -e TZ=America/New_York systools sys-info
```

## Performance

The container is optimized for performance:

- Multi-stage build for smaller image size
- Minimal dependencies
- Efficient layer caching
- Resource limits to prevent resource exhaustion

## Monitoring

Monitor container resource usage:

```bash
# View resource usage
docker stats <container_id>

# View logs
docker logs <container_id>
```
