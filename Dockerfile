# SysTools Docker Image
# Multi-stage build for optimized production image

# Build stage
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies for building
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create and set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --user -r requirements.txt

# Production stage
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/root/.local/bin:$PATH"

# Install runtime system dependencies
RUN apt-get update && apt-get install -y \
    # Core utilities
    bash \
    coreutils \
    findutils \
    grep \
    sed \
    awk \
    # System information tools
    procps \
    lsof \
    net-tools \
    # Disk utilities
    util-linux \
    # Build tools (for build-helper)
    make \
    gcc \
    g++ \
    # Network tools
    iputils-ping \
    curl \
    wget \
    # Text processing
    less \
    vim-tiny \
    # JSON processing
    jq \
    # Clean up
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create non-root user for security
RUN groupadd -r systools && useradd -r -g systools systools

# Copy Python packages from builder stage
COPY --from=builder /root/.local /root/.local

# Set working directory
WORKDIR /app

# Copy application code
COPY systools/ ./systools/
COPY setup.py .
COPY README.md .

# Install the application
RUN pip install --user .

# Make bash scripts executable
RUN find ./systools/bash_tools -name "*.sh" -exec chmod +x {} \;

# Create directories for data and logs
RUN mkdir -p /data /logs && \
    chown -R systools:systools /data /logs /app

# Switch to non-root user
USER systools

# Set default command
ENTRYPOINT ["systools"]

# Default arguments (show help)
CMD ["--help"]

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD systools --version > /dev/null || exit 1

# Labels for metadata
LABEL maintainer="SysTools Contributors <systools@example.com>" \
      version="1.0.0" \
      description="A collection of Linux/Bash CLI utilities for debugging, data wrangling, log parsing, and build automation" \
      org.opencontainers.image.title="SysTools" \
      org.opencontainers.image.description="A collection of Linux/Bash CLI utilities for debugging, data wrangling, log parsing, and build automation" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.authors="SysTools Contributors" \
      org.opencontainers.image.url="https://github.com/sukanyaghosh74/systools" \
      org.opencontainers.image.source="https://github.com/sukanyaghosh74/systools" \
      org.opencontainers.image.licenses="MIT"
