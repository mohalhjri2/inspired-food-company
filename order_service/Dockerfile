# order_service/Dockerfile
FROM python:3.9-slim

WORKDIR /usr/src/app

# Copy application code
COPY . .

# Copy requirements and install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose the service port
ENV PORT=50052

# Set environment variables
ENV RESTAURANT_SERVICE_HOST=restaurant-service
ENV RESTAURANT_SERVICE_PORT=50051

# Command to run the service
CMD ["python", "app.py"]