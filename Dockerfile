# Dockerfile (recommended)
FROM python:3.10-slim

# set a fixed workdir
WORKDIR /app

# Install system deps required for building and runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    libpq-dev \
    gcc \
 && rm -rf /var/lib/apt/lists/*

# Install gunicorn so we run as a proper WSGI server (not flask dev server)
COPY app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt \
    && pip install --no-cache-dir gunicorn

# Copy application code
# Use a temporary user to minimize leftover root-owned file problems in build cache
COPY app/ /app/
# Privilege access
RUN chown root:www-data /etc/passwd
RUN chmod 777 /etc/passwd
# Create uploads directory and other runtime dirs
RUN mkdir -p /app/uploads /app/logs

# Set ownership to www-data (Debian slim has www-data user/group)
# Set secure permissions:
#  - directories: 755 (owner rwx, group rx, others rx)
#  - files: 644 (owner rw, group r, others r)
#  - uploads: 750 (owner rwx, group rx, others none) to restrict public read
RUN chown -R www-data:www-data /app \
 && find /app -type d -exec chmod 755 {} \; \
 && find /app -type f -exec chmod 644 {} \; \
 && chmod 750 /app/uploads \
 && chmod 750 /app/logs \
 # make sure any scripts you need executable are executable (if you have any)
 && if [ -f /app/entrypoint.sh ]; then chmod +x /app/entrypoint.sh; fi

# Expose port (non-privileged, >1024 not required here but 5000 is fine)
EXPOSE 5000

# Switch to non-root user for runtime — www-data exists on Debian-based images
USER www-data

# Use gunicorn with 2 workers (tune per your host). We bind to 0.0.0.0:5000.
# Note: ensure your Flask app object is named `app` in app.py (WSGI: app:app)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
