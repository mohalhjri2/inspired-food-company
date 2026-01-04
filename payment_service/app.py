import os
import grpc
import json
import sqlite3
import uuid
from concurrent import futures
import payment_pb2
import payment_pb2_grpc

class PaymentService(payment_pb2_grpc.PaymentServiceServicer):
    def __init__(self):
        self.conn = sqlite3.connect("payments.db", check_same_thread=False)
        self.create_table()

    def create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    transaction_id TEXT PRIMARY KEY,
                    order_id TEXT NOT NULL,
                    customer_id TEXT NOT NULL,
                    amount REAL NOT NULL,
                    status TEXT NOT NULL
                )
            """)

    def ProcessPayment(self, request, context):
        try:
            transaction_id = str(uuid.uuid4())

            with self.conn:
                self.conn.execute("""
                    INSERT INTO payments (transaction_id, order_id, customer_id, amount, status)
                    VALUES (?, ?, ?, ?, ?)
                """, (transaction_id, request.order_id, request.customer_id, request.amount, "Success"))

            return payment_pb2.PaymentResponse(transaction_id=transaction_id, status="Success")
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return payment_pb2.PaymentResponse(transaction_id="", status="Failed")

    def GetPayment(self, request, context):
        try:
            cur = self.conn.cursor()
            cur.execute("SELECT transaction_id, status FROM payments WHERE transaction_id = ?", (request.transaction_id,))
            result = cur.fetchone()

            if not result:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Transaction not found.")
                return payment_pb2.PaymentResponse(transaction_id="", status="Not Found")

            transaction_id, status = result
            return payment_pb2.PaymentResponse(transaction_id=transaction_id, status=status)

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return payment_pb2.PaymentResponse(transaction_id="", status="Error")

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    payment_pb2_grpc.add_PaymentServiceServicer_to_server(PaymentService(), server)
    server.add_insecure_port("[::]:50052")
    server.start()
    print("Payment Service running on port 50052")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
