import os
import grpc
import json
import sqlite3
import datastore_pb2
import datastore_pb2_grpc
from concurrent import futures

class DatastoreService(datastore_pb2_grpc.DatastoreServiceServicer):
    def __init__(self):
        self.conn = sqlite3.connect("items.db", check_same_thread=False)
        self.create_table()

    def create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    item_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    price REAL NOT NULL
                )
            """)

    def AddItem(self, request, context):
        try:
            with self.conn:
                self.conn.execute("""
                    INSERT INTO items (item_id, name, description, price)
                    VALUES (?, ?, ?, ?)
                """, (request.item_id, request.name, request.description, request.price))

            return datastore_pb2.ItemResponse(success=True, message="Item added successfully.")
        except sqlite3.IntegrityError:
            context.set_code(grpc.StatusCode.ALREADY_EXISTS)
            context.set_details("Item ID already exists.")
            return datastore_pb2.ItemResponse(success=False, message="Item already exists.")

    def GetItem(self, request, context):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM items WHERE item_id=?", (request.item_id,))
        row = cur.fetchone()

        if not row:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Item not found.")
            return datastore_pb2.Item()

        item_id, name, description, price = row
        return datastore_pb2.Item(item_id=item_id, name=name, description=description, price=price)

    def UpdateItem(self, request, context):
        with self.conn:
            cur = self.conn.execute("UPDATE items SET name=?, description=?, price=? WHERE item_id=?", 
                                    (request.name, request.description, request.price, request.item_id))
            if cur.rowcount == 0:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Item not found.")
                return datastore_pb2.ItemResponse(success=False, message="Item not found.")

        return datastore_pb2.ItemResponse(success=True, message="Item updated successfully.")

    def DeleteItem(self, request, context):
        with self.conn:
            cur = self.conn.execute("DELETE FROM items WHERE item_id=?", (request.item_id,))
            if cur.rowcount == 0:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Item not found.")
                return datastore_pb2.ItemResponse(success=False, message="Item not found.")

        return datastore_pb2.ItemResponse(success=True, message="Item deleted successfully.")

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    datastore_pb2_grpc.add_DatastoreServiceServicer_to_server(DatastoreService(), server)
    server.add_insecure_port("[::]:50055")
    server.start()
    print("Datastore Service running on port 50055")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
