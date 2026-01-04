# restaurant_service/Dockerfile
FROM python:3.9-slim

WORKDIR /usr/src/app

# Copy requirements and install dependencies
COPY . .
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto files and generate Python code
# COPY ../proto/restaurant.proto .
# RUN python3 -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. restaurant.proto

# # Copy application code
# COPY . .

# Set environment variables
ENV PORT=50051

# Command to run the service
CMD ["python", "app.py"]