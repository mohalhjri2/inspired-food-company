import os
import grpc
import json
import sqlite3
from concurrent import futures
import delivery_pb2
import delivery_pb2_grpc

class DeliveryService(delivery_pb2_grpc.DeliveryServiceServicer):
    def __init__(self):
        self.conn = sqlite3.connect("deliveries.db", check_same_thread=False)
        self.create_table()

    def create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS deliveries (
                    order_id TEXT PRIMARY KEY,
                    driver_id TEXT NOT NULL,
                    status TEXT NOT NULL
                )
            """)

    def AssignDelivery(self, request, context):
        try:
            with self.conn:
                self.conn.execute("""
                    INSERT INTO deliveries (order_id, driver_id, status)
                    VALUES (?, ?, ?)
                """, (request.order_id, request.driver_id, "ASSIGNED"))

            return delivery_pb2.DeliveryResponse(order_id=request.order_id, status="ASSIGNED")
        except sqlite3.IntegrityError:
            context.set_code(grpc.StatusCode.ALREADY_EXISTS)
            context.set_details("Delivery already assigned for this order.")
            return delivery_pb2.DeliveryResponse(order_id=request.order_id, status="ALREADY_ASSIGNED")

    def GetDeliveryStatus(self, request, context):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM deliveries WHERE order_id=?", (request.order_id,))
        row = cur.fetchone()

        if not row:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Delivery not found.")
            return delivery_pb2.DeliveryResponse(order_id=request.order_id, status="NOT_FOUND")

        order_id, driver_id, status = row
        return delivery_pb2.DeliveryResponse(order_id=order_id, status=status)

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    delivery_pb2_grpc.add_DeliveryServiceServicer_to_server(DeliveryService(), server)
    server.add_insecure_port("[::]:50054")
    server.start()
    print("Delivery Service running on port 50054")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
