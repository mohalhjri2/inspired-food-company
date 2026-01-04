import os
import grpc
import json
import sqlite3
import uuid
from concurrent import futures
import order_pb2
import order_pb2_grpc
import datastore_pb2
import datastore_pb2_grpc

class OrderService(order_pb2_grpc.OrderServiceServicer):
    def __init__(self):
        """Initialize SQLite database and gRPC connection to Datastore Service."""
        self.conn = sqlite3.connect("orders.db", check_same_thread=False)
        self.create_table()
        self.datastore_channel = grpc.insecure_channel("localhost:50055")
        self.datastore_stub = datastore_pb2_grpc.DatastoreServiceStub(self.datastore_channel)

    def create_table(self):
        """Creates the orders table in SQLite if it does not exist."""
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    restaurant_id TEXT NOT NULL,
                    items TEXT NOT NULL,
                    status TEXT NOT NULL
                )
            """)

    def fetch_items_from_datastore(self, item_ids):
        """Fetch item details from Datastore Service based on item IDs."""
        items = []
        for item_id in item_ids:
            item_request = datastore_pb2.GetItemRequest(item_id=item_id)
            item_response = self.datastore_stub.GetItem(item_request)
            if item_response.item_id:
                items.append({
                    "item_id": item_response.item_id,
                    "name": item_response.name,
                    "description": item_response.description,
                    "price": item_response.price
                })
        return items

    def CreateOrder(self, request, context):
        try:
            order_id = str(uuid.uuid4())

            # Store items directly (no need to fetch again from datastore)
            items = []
            for item in request.items:
                items.append({
                    "item_id": item.item_id,
                    "name": item.name,
                    "description": item.description,
                    "price": item.price
                })

            if not items:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details("Items cannot be empty.")
                return order_pb2.OrderResponse(success=False, message="Items list is empty.")

            with self.conn:
                self.conn.execute("""
                    INSERT INTO orders (order_id, user_id, restaurant_id, items, status)
                    VALUES (?, ?, ?, ?, ?)
                """, (order_id, request.user_id, request.restaurant_id, json.dumps(items), "PENDING"))

            return order_pb2.OrderResponse(success=True, message="Order created successfully.")

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return order_pb2.OrderResponse(success=False, message="Failed to create order.")

    def GetOrder(self, request, context):
        """Retrieves an order by order ID."""
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM orders WHERE order_id=?", (request.order_id,))
        row = cur.fetchone()

        if not row:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Order not found.")
            return order_pb2.Order()

        order_id, user_id, restaurant_id, items_json, status = row
        items = json.loads(items_json)

        return order_pb2.Order(
            order_id=order_id,
            user_id=user_id,
            restaurant_id=restaurant_id,
            items=[datastore_pb2.Item(**item) for item in items],
            status=status
        )

    def UpdateOrder(self, request, context):
        """Updates an existing order."""
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM orders WHERE order_id=?", (request.order_id,))
        row = cur.fetchone()

        if not row:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Order not found.")
            return order_pb2.OrderResponse(success=False, message="Order not found.", order_id="")
        
        # updated_items = self.fetch_items_from_datastore(request.item_ids)
        updated_items = []
        for item in request.items:
            updated_items.append({
                "item_id": item.item_id,
                "name": item.name,
                "description": item.description,
                "price": item.price
            })

        with self.conn:
            self.conn.execute("""
                UPDATE orders SET user_id=?, restaurant_id=?, items=?, status=? WHERE order_id=?
            """, (request.user_id, request.restaurant_id, json.dumps(updated_items), request.status, request.order_id))

        return order_pb2.OrderResponse(success=True, message="Order updated successfully.", order_id=request.order_id)

    def DeleteOrder(self, request, context):
        """Deletes an order by order ID."""
        cur = self.conn.cursor()
        cur.execute("DELETE FROM orders WHERE order_id=?", (request.order_id,))
        self.conn.commit()

        if cur.rowcount == 0:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Order not found.")
            return order_pb2.OrderResponse(success=False, message="Order not found.", order_id="")

        return order_pb2.OrderResponse(success=True, message="Order deleted successfully.", order_id=request.order_id)

    def ListOrders(self, request, context):
        """Lists all orders in the system."""
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM orders")
        rows = cur.fetchall()
        orders = []

        for row in rows:
            order_id, user_id, restaurant_id, items_json, status = row
            items = json.loads(items_json)
            orders.append(order_pb2.Order(
                order_id=order_id,
                user_id=user_id,
                restaurant_id=restaurant_id,
                items=[datastore_pb2.Item(**item) for item in items],
                status=status
            ))

        return order_pb2.OrderList(orders=orders)

def serve():
    """Starts the gRPC Order Service."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    order_pb2_grpc.add_OrderServiceServicer_to_server(OrderService(), server)
    server.add_insecure_port("[::]:50053")
    server.start()
    print("Order Service running on port 50053")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
