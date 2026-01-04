import os
import grpc
import json
import sqlite3
from concurrent import futures
import restaurant_pb2
import restaurant_pb2_grpc

DATABASE_FILE = "restaurant.db"

class RestaurantService(restaurant_pb2_grpc.RestaurantServiceServicer):
    def __init__(self):
        self._initialize_database()

    def _initialize_database(self):
        """Initialize SQLite database and create the necessary table."""
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS restaurants (
                restaurant_id TEXT PRIMARY KEY,
                name TEXT,
                description TEXT,
                address TEXT,
                phone TEXT,
                cuisines TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def CreateRestaurant(self, request, context):
        try:
            restaurant_id = request.restaurant_id
            cuisines_list = list(request.cuisines)
            
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()

            # Check if the restaurant ID already exists
            cursor.execute("SELECT 1 FROM restaurants WHERE restaurant_id = ?", (restaurant_id,))
            if cursor.fetchone():
                context.set_code(grpc.StatusCode.ALREADY_EXISTS)
                context.set_details("Restaurant ID already exists.")
                return restaurant_pb2.RestaurantResponse()

            # Insert into the database
            cursor.execute('''
                INSERT INTO restaurants (restaurant_id, name, description, address, phone, cuisines)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (restaurant_id, request.name, request.description, request.address, request.phone, json.dumps(cuisines_list)))

            conn.commit()
            conn.close()

            return restaurant_pb2.RestaurantResponse(
                restaurant_id=restaurant_id,
                name=request.name,
                description=request.description,
                address=request.address,
                phone=request.phone,
                cuisines=cuisines_list
            )
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return restaurant_pb2.RestaurantResponse()

    def GetRestaurant(self, request, context):
        """Retrieves restaurant details by ID."""
        try:
            restaurant_id = request.restaurant_id

            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute("SELECT name, description, address, phone, cuisines FROM restaurants WHERE restaurant_id = ?", (restaurant_id,))
            row = cursor.fetchone()
            conn.close()

            if not row:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Restaurant not found.")
                return restaurant_pb2.RestaurantResponse()

            return restaurant_pb2.RestaurantResponse(
                restaurant_id=restaurant_id,
                name=row[0],
                description=row[1],
                address=row[2],
                phone=row[3],
                cuisines=json.loads(row[4])
            )
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return restaurant_pb2.RestaurantResponse()

def serve():
    """Starts the gRPC server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    restaurant_pb2_grpc.add_RestaurantServiceServicer_to_server(RestaurantService(), server)
    port = os.getenv("PORT", "50051")
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"Restaurant Service running on port {port}")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
