import unittest
import sqlite3
from unittest.mock import Mock
import json

import order_pb2
import order_pb2_grpc
import datastore_pb2

from app import OrderService


class TestOrderService(unittest.TestCase):

    def setUp(self):
        self.service = OrderService()
        self.mock_context = Mock()
        self.service.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.service.create_table()

    def test_create_order_success(self):
        items = [
            datastore_pb2.Item(item_id="101", name="Pizza", description="Delicious pizza", price=12.99),
            datastore_pb2.Item(item_id="102", name="Burger", description="Juicy burger", price=9.99)
        ]
        request = order_pb2.CreateOrderRequest(user_id="5", restaurant_id="1", items=items)
        response = self.service.CreateOrder(request, self.mock_context)
        self.assertTrue(response.success)
        self.assertEqual(response.message, "Order created successfully.")

    def test_create_order_empty_items(self):
        request = order_pb2.CreateOrderRequest(user_id="5", restaurant_id="1", items=[])
        response = self.service.CreateOrder(request, self.mock_context)
        self.assertFalse(response.success)
        self.mock_context.set_code.assert_called()

    def test_get_order_not_found(self):
        request = order_pb2.GetOrderRequest(order_id="nonexistent")
        response = self.service.GetOrder(request, self.mock_context)
        self.assertEqual(response.order_id, "")
        self.mock_context.set_code.assert_called()

    def test_update_order_not_found(self):
        items = [
            datastore_pb2.Item(item_id="101", name="Pizza", description="Extra cheese", price=13.99)
        ]
        request = order_pb2.UpdateOrderRequest(order_id="missing", user_id="5", restaurant_id="1", items=items, status="CONFIRMED")
        response = self.service.UpdateOrder(request, self.mock_context)
        self.assertFalse(response.success)
        self.mock_context.set_code.assert_called()

    def test_delete_order_not_found(self):
        request = order_pb2.GetOrderRequest(order_id="missing")
        response = self.service.DeleteOrder(request, self.mock_context)
        self.assertFalse(response.success)
        self.mock_context.set_code.assert_called()

    def test_list_orders_initially_empty(self):
        response = self.service.ListOrders(order_pb2.Empty(), self.mock_context)
        self.assertEqual(len(response.orders), 0)


if __name__ == '__main__':
    unittest.main()
