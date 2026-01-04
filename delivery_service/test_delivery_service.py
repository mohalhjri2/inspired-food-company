import unittest
import sqlite3
from unittest.mock import Mock

import delivery_pb2
import delivery_pb2_grpc
from app import DeliveryService


class TestDeliveryService(unittest.TestCase):

    def setUp(self):
        # in-memory DB for test isolation
        self.service = DeliveryService()
        self.service.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.service.create_table()

        self.mock_context = Mock()

    def test_assign_delivery_success(self):
        request = delivery_pb2.DeliveryRequest(order_id="order-001", driver_id="driver-1")
        response = self.service.AssignDelivery(request, self.mock_context)
        self.assertEqual(response.order_id, "order-001")
        self.assertEqual(response.status, "ASSIGNED")

    def test_assign_delivery_already_exists(self):
        request = delivery_pb2.DeliveryRequest(order_id="order-001", driver_id="driver-1")
        self.service.AssignDelivery(request, self.mock_context)  # First call
        response = self.service.AssignDelivery(request, self.mock_context)  # Duplicate
        self.assertEqual(response.status, "ALREADY_ASSIGNED")
        self.mock_context.set_code.assert_called()

    def test_get_delivery_status_found(self):
        with self.service.conn:
            self.service.conn.execute(
                "INSERT INTO deliveries VALUES (?, ?, ?)", ("order-001", "driver-1", "ASSIGNED")
            )
        request = delivery_pb2.DeliveryRequest(order_id="order-001", driver_id="driver-1")
        response = self.service.GetDeliveryStatus(request, self.mock_context)
        self.assertEqual(response.order_id, "order-001")
        self.assertEqual(response.status, "ASSIGNED")

    def test_get_delivery_status_not_found(self):
        request = delivery_pb2.DeliveryRequest(order_id="missing-order", driver_id="driver-1")
        response = self.service.GetDeliveryStatus(request, self.mock_context)
        self.assertEqual(response.status, "NOT_FOUND")
        self.mock_context.set_code.assert_called()


if __name__ == "__main__":
    unittest.main()
