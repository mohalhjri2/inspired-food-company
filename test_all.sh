#!/bin/bash

echo "Running Datastore Service Tests..."

python3 client.py datastore AddItem '{"item_id": "101", "name": "Pizza", "description": "Delicious cheesy pizza", "price": 12.99}'
python3 client.py datastore AddItem '{"item_id": "102", "name": "Burger", "description": "Juicy cheeseburger", "price": 9.99}'
python3 client.py datastore UpdateItem '{"item_id": "102", "name": "Burger", "description": "Updated burger", "price": 10.99}'
python3 client.py datastore GetItem '{"item_id": "101"}'
python3 client.py datastore ListItems '{}'
python3 client.py datastore DeleteItem '{"item_id": "102"}'
python3 client.py datastore ListItems '{}'

echo "Running Restaurant Service Tests..."

python3 client.py restaurant CreateRestaurant '{"restaurant_id": "1", "name": "Italian Bistro", "description": "Authentic Italian Cuisine", "address": "123 Main St", "phone": "555-1234", "cuisines": ["Italian", "Pasta"]}'
python3 client.py restaurant CreateRestaurant '{"restaurant_id": "2", "name": "Burger Place", "description": "Burger specialists", "address": "456 Side St", "phone": "555-5678", "cuisines": ["American", "Burgers"]}'
python3 client.py restaurant GetRestaurant '{"restaurant_id": "1"}'
python3 client.py restaurant GetRestaurant '{"restaurant_id": "2"}'

echo "Running Order Service Tests..."

python3 client.py order CreateOrder '{"user_id": "5", "restaurant_id": "1", "items": [{"item_id": "101"}, {"item_id": "102"}]}'
ORDER_ID=$(python3 client.py order ListOrders '{}' | grep 'order_id' | head -n1 | awk -F '"' '{print $2}')
python3 client.py order GetOrder "{\"order_id\": \"$ORDER_ID\"}"
python3 client.py order UpdateOrder "{\"order_id\": \"$ORDER_ID\", \"user_id\": \"5\", \"restaurant_id\": \"1\", \"items\": [{\"item_id\": \"101\"}], \"status\": \"CONFIRMED\"}"
python3 client.py order ListOrders '{}'

echo "Running Payment Service Tests..."

python3 client.py payment ProcessPayment "{\"order_id\": \"$ORDER_ID\", \"customer_id\": \"5\", \"amount\": 12.99}"
TRANSACTION_ID=$(python3 client.py payment ProcessPayment "{\"order_id\": \"$ORDER_ID\", \"customer_id\": \"5\", \"amount\": 12.99}" | grep 'transaction_id' | head -n1 | awk -F '"' '{print $2}')
python3 client.py payment GetPayment "{\"transaction_id\": \"$TRANSACTION_ID\"}"

echo "Running Delivery Service Tests..."

python3 client.py delivery AssignDelivery "{\"order_id\": \"$ORDER_ID\", \"driver_id\": \"10\"}"
python3 client.py delivery GetDeliveryStatus "{\"order_id\": \"$ORDER_ID\"}"

echo "All tests completed!"

# give me some commands to test the services via client