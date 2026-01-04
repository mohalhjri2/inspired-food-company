import unittest
import sqlite3
from unittest.mock import Mock
import uuid

import payment_pb2
import payment_pb2_grpc

from app import PaymentService


class TestPaymentService(unittest.TestCase):

    def setUp(self):
        self.service = PaymentService()
        self.mock_context = Mock()
        self.service.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.service.create_table()

    def test_process_payment_success(self):
        request = payment_pb2.PaymentRequest(order_id="ORDER123", customer_id="CUST456", amount=20.5)
        response = self.service.ProcessPayment(request, self.mock_context)

        self.assertEqual(response.status, "Success")
        self.assertNotEqual(response.transaction_id, "")

        # Validate entry in database
        cur = self.service.conn.cursor()
        cur.execute("SELECT * FROM payments WHERE transaction_id=?", (response.transaction_id,))
        row = cur.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[1], "ORDER123")

    def test_get_payment_found(self):
        # First insert a known transaction
        transaction_id = str(uuid.uuid4())
        with self.service.conn:
            self.service.conn.execute("""
                INSERT INTO payments (transaction_id, order_id, customer_id, amount, status)
                VALUES (?, ?, ?, ?, ?)
            """, (transaction_id, "ORDER789", "CUST999", 35.0, "Success"))

        request = payment_pb2.PaymentLookupRequest(transaction_id=transaction_id)
        response = self.service.GetPayment(request, self.mock_context)

        self.assertEqual(response.transaction_id, transaction_id)
        self.assertEqual(response.status, "Success")

    def test_get_payment_not_found(self):
        request = payment_pb2.PaymentLookupRequest(transaction_id="nonexistent-id")
        response = self.service.GetPayment(request, self.mock_context)

        self.assertEqual(response.status, "Not Found")
        self.assertEqual(response.transaction_id, "")
        self.mock_context.set_code.assert_called()

    def test_process_payment_failure(self):
        # Simulate DB error by closing connection
        self.service.conn.close()

        request = payment_pb2.PaymentRequest(order_id="ORDERFAIL", customer_id="CUSTFAIL", amount=99.99)
        response = self.service.ProcessPayment(request, self.mock_context)

        self.assertEqual(response.status, "Failed")
        self.assertEqual(response.transaction_id, "")
        self.mock_context.set_code.assert_called()


if __name__ == '__main__':
    unittest.main()
