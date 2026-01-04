import unittest
import sqlite3
from unittest.mock import Mock

import datastore_pb2
import datastore_pb2_grpc
from app import DatastoreService


class TestDatastoreService(unittest.TestCase):

    def setUp(self):
        # in-memory SQLite DB for testing
        self.service = DatastoreService()
        self.service.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.service.create_table()

        # Mock gRPC context
        self.mock_context = Mock()

    def test_add_item_success(self):
        request = datastore_pb2.Item(item_id="item1", name="Pizza", description="Tasty", price=12.99)
        response = self.service.AddItem(request, self.mock_context)
        self.assertTrue(response.success)
        self.assertEqual(response.message, "Item added successfully.")

    def test_add_item_already_exists(self):
        request = datastore_pb2.Item(item_id="item1", name="Pizza", description="Tasty", price=12.99)
        self.service.AddItem(request, self.mock_context)  # First insert
        response = self.service.AddItem(request, self.mock_context)  # Duplicate
        self.assertFalse(response.success)
        self.assertEqual(response.message, "Item already exists.")
        self.mock_context.set_code.assert_called()

    def test_get_item_found(self):
        # Insert directly
        with self.service.conn:
            self.service.conn.execute(
                "INSERT INTO items VALUES (?, ?, ?, ?)", ("item1", "Pizza", "Tasty", 12.99)
            )

        request = datastore_pb2.GetItemRequest(item_id="item1")
        response = self.service.GetItem(request, self.mock_context)
        self.assertEqual(response.item_id, "item1")
        self.assertEqual(response.name, "Pizza")

    def test_get_item_not_found(self):
        request = datastore_pb2.GetItemRequest(item_id="nonexistent")
        response = self.service.GetItem(request, self.mock_context)
        self.assertEqual(response.item_id, "")
        self.mock_context.set_code.assert_called()

    def test_update_item_success(self):
        with self.service.conn:
            self.service.conn.execute("INSERT INTO items VALUES (?, ?, ?, ?)", ("item1", "Pizza", "Tasty", 10.99))

        request = datastore_pb2.Item(item_id="item1", name="Updated", description="Better", price=14.99)
        response = self.service.UpdateItem(request, self.mock_context)
        self.assertTrue(response.success)
        self.assertEqual(response.message, "Item updated successfully.")

    def test_update_item_not_found(self):
        request = datastore_pb2.Item(item_id="unknown", name="None", description="N/A", price=0)
        response = self.service.UpdateItem(request, self.mock_context)
        self.assertFalse(response.success)
        self.mock_context.set_code.assert_called()

    def test_delete_item_success(self):
        with self.service.conn:
            self.service.conn.execute("INSERT INTO items VALUES (?, ?, ?, ?)", ("item1", "Pizza", "Tasty", 10.99))

        request = datastore_pb2.GetItemRequest(item_id="item1")
        response = self.service.DeleteItem(request, self.mock_context)
        self.assertTrue(response.success)

    def test_delete_item_not_found(self):
        request = datastore_pb2.GetItemRequest(item_id="missing")
        response = self.service.DeleteItem(request, self.mock_context)
        self.assertFalse(response.success)
        self.mock_context.set_code.assert_called()


if __name__ == "__main__":
    unittest.main()
