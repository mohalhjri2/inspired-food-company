FROM python:3.9-slim

WORKDIR /usr/src/app

# Copy application code
COPY . .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose the service port
EXPOSE 50055

# Environment variables
ENV NAME DatastoreService

# Start the service
CMD ["python", "app.py"]
