
# 1. Base image
FROM python:3.12-slim

# 2. Set workdir inside container
WORKDIR /app

# 3. Copy requirements first for caching
COPY requirements.txt .

# 4. Upgrade pip and install Python packages
RUN pip install --upgrade pip \
  && pip install -r requirements.txt

# 5. Copy project files
COPY . .

# 6. Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 7. Expose Django default port
EXPOSE 8000

# 8. Run Django development server
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]