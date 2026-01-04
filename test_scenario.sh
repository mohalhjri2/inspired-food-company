#!/bin/bash

echo "Running Order Flow Scenario Test..."

echo "STEP 1: Adding items to Datastore"
python3 client.py datastore AddItem '{"item_id": "101", "name": "Pizza", "description": "Delicious cheesy pizza", "price": 12.99}'
python3 client.py datastore AddItem '{"item_id": "102", "name": "Burger", "description": "Juicy cheeseburger", "price": 9.99}'

echo "STEP 2: Creating Restaurant"
python3 client.py restaurant CreateRestaurant '{"restaurant_id": "1", "name": "Italian Bistro", "description": "Authentic Italian", "address": "123 Main St", "phone": "555-1234", "cuisines": ["Italian", "Pasta"]}'

echo "STEP 3: User places an order (CreateOrder)"
python3 client.py order CreateOrder '{"user_id": "5", "restaurant_id": "1", "items": [{"item_id": "101"}, {"item_id": "102"}]}'

# Capture the newly created order_id
ORDER_ID=$(python3 client.py order ListOrders '{}' | grep 'order_id' | head -n1 | awk -F '"' '{print $2}')
echo "Captured Order ID: $ORDER_ID"

echo "STEP 4: Order status is PENDING by default"
python3 client.py order GetOrder "{\"order_id\": \"$ORDER_ID\"}"

echo "STEP 5: Requesting Payment (ProcessPayment)"
python3 client.py payment ProcessPayment "{\"order_id\": \"$ORDER_ID\", \"customer_id\": \"5\", \"amount\": 22.98}"

# Capture the transaction ID
TRANSACTION_ID=$(python3 client.py payment ProcessPayment "{\"order_id\": \"$ORDER_ID\", \"customer_id\": \"5\", \"amount\": 22.98}" | grep 'transaction_id' | head -n1 | awk -F '"' '{print $2}')
echo "Captured Transaction ID: $TRANSACTION_ID"

echo "STEP 6: Updating Order Status to CONFIRMED"
python3 client.py order UpdateOrder "{\"order_id\": \"$ORDER_ID\", \"user_id\": \"5\", \"restaurant_id\": \"1\", \"items\": [{\"item_id\": \"101\"}, {\"item_id\": \"102\"}], \"status\": \"CONFIRMED\"}"
python3 client.py order GetOrder "{\"order_id\": \"$ORDER_ID\"}"

echo "STEP 7: Assigning Delivery"
python3 client.py delivery AssignDelivery "{\"order_id\": \"$ORDER_ID\", \"driver_id\": \"10\"}"

echo "STEP 8: Updating Order Status to OUT_FOR_DELIVERY"
python3 client.py order UpdateOrder "{\"order_id\": \"$ORDER_ID\", \"user_id\": \"5\", \"restaurant_id\": \"1\", \"items\": [{\"item_id\": \"101\"}, {\"item_id\": \"102\"}], \"status\": \"OUT_FOR_DELIVERY\"}"
python3 client.py order GetOrder "{\"order_id\": \"$ORDER_ID\"}"

echo "STEP 9: Marking Order as COMPLETED"
python3 client.py order UpdateOrder "{\"order_id\": \"$ORDER_ID\", \"user_id\": \"5\", \"restaurant_id\": \"1\", \"items\": [{\"item_id\": \"101\"}, {\"item_id\": \"102\"}], \"status\": \"COMPLETED\"}"
python3 client.py order GetOrder "{\"order_id\": \"$ORDER_ID\"}"

echo "Order Flow Test Completed!"
