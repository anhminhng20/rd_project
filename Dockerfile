# Use Python 3.13 as base image
FROM python:3.13-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    gcc \
    python3-dev \
    musl-dev \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Set UV environment variables
ENV PYRIGHT_PYTHON_IGNORE_WARNINGS=1 \
    UV_PROJECT_ENVIRONMENT=/usr/local \
    UV_NO_CACHE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_SYSTEM_PYTHON=1 \
    UV_LINK_MODE=copy \
    UV_NO_PROGRESS=1

# Copy project files
COPY . ./

# Install Python dependencies using uv (including dev dependencies for linting/type checking)
RUN uv sync --all-groups --no-install-project --frozen

# Copy rest of the project
COPY . /app/

# Collect static files (will be useful later)
RUN python manage.py collectstatic --noinput || true

# Expose port
EXPOSE 8000

# Run the application with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "rd_project.wsgi:application"]
