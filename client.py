import grpc
import json
import sys

sys.path.append('./restaurant_service')
import restaurant_pb2
import restaurant_pb2_grpc

sys.path.append('./payment_service')
import payment_pb2
import payment_pb2_grpc

sys.path.append('./order_service')
import order_pb2
import order_pb2_grpc

sys.path.append('./delivery_service')
import delivery_pb2
import delivery_pb2_grpc

sys.path.append('./datastore_service')
import datastore_pb2
import datastore_pb2_grpc


class MicroserviceClient:
    def __init__(self):
        """Initialize gRPC channels and stubs for all services"""
        self.order_channel = grpc.insecure_channel("localhost:50053")
        self.order_stub = order_pb2_grpc.OrderServiceStub(self.order_channel)

        self.payment_channel = grpc.insecure_channel("localhost:50052")
        self.payment_stub = payment_pb2_grpc.PaymentServiceStub(self.payment_channel)

        self.restaurant_channel = grpc.insecure_channel("localhost:50051")
        self.restaurant_stub = restaurant_pb2_grpc.RestaurantServiceStub(self.restaurant_channel)

        self.delivery_channel = grpc.insecure_channel("localhost:50054")
        self.delivery_stub = delivery_pb2_grpc.DeliveryServiceStub(self.delivery_channel)

        self.datastore_channel = grpc.insecure_channel("localhost:50055")
        self.datastore_stub = datastore_pb2_grpc.DatastoreServiceStub(self.datastore_channel)

    def run_command(self, service_name, method, json_data):
        """Runs the appropriate gRPC call based on the command."""
        try:
            print(f"Sending request to {service_name} -> {method} with data: {json_data}")

            data = json.loads(json_data)

            if service_name == "datastore":
                if method == "AddItem":
                    request = datastore_pb2.Item(**data)
                    response = self.datastore_stub.AddItem(request)
                elif method == "GetItem":
                    request = datastore_pb2.GetItemRequest(item_id=data["item_id"])
                    response = self.datastore_stub.GetItem(request)
                elif method == "UpdateItem":
                    request = datastore_pb2.Item(**data)
                    response = self.datastore_stub.UpdateItem(request)
                elif method == "DeleteItem":
                    request = datastore_pb2.GetItemRequest(item_id=data["item_id"])
                    response = self.datastore_stub.DeleteItem(request)
                elif method == "ListItems":
                    request = datastore_pb2.Empty()
                    response = self.datastore_stub.ListItems(request)
                else:
                    print(f"Method {method} not recognized for {service_name}")
                    return

            elif service_name == "order":
                if method == "CreateOrder":
                    request = order_pb2.CreateOrderRequest(**data)
                    response = self.order_stub.CreateOrder(request)
                elif method == "GetOrder":
                    request = order_pb2.GetOrderRequest(order_id=data["order_id"])
                    response = self.order_stub.GetOrder(request)
                elif method == "UpdateOrder":
                    request = order_pb2.UpdateOrderRequest(**data)
                    response = self.order_stub.UpdateOrder(request)
                elif method == "DeleteOrder":
                    request = order_pb2.GetOrderRequest(order_id=data["order_id"])
                    response = self.order_stub.DeleteOrder(request)
                elif method == "ListOrders":
                    request = order_pb2.Empty()
                    response = self.order_stub.ListOrders(request)
                else:
                    print(f"Method {method} not recognized for {service_name}")
                    return

            elif service_name == "restaurant":
                if method == "CreateRestaurant":
                    request = restaurant_pb2.RestaurantRequest(**data)
                    response = self.restaurant_stub.CreateRestaurant(request)
                elif method == "GetRestaurant":
                    request = restaurant_pb2.GetRestaurantRequest(restaurant_id=data["restaurant_id"])
                    response = self.restaurant_stub.GetRestaurant(request)
                else:
                    print(f"Method {method} not recognized for {service_name}")
                    return

            elif service_name == "payment":
                if method == "ProcessPayment":
                    request = payment_pb2.PaymentRequest(**data)
                    response = self.payment_stub.ProcessPayment(request)
                elif method == "GetPayment":
                    request = payment_pb2.PaymentLookupRequest(transaction_id=data["transaction_id"])
                    response = self.payment_stub.GetPayment(request)
                else:
                    print(f"Method {method} not recognized for {service_name}")
                    return

            elif service_name == "delivery":
                if method == "AssignDelivery":
                    request = delivery_pb2.DeliveryRequest(**data)
                    response = self.delivery_stub.AssignDelivery(request)
                elif method == "GetDeliveryStatus":
                    request = delivery_pb2.DeliveryStatusRequest(order_id=data["order_id"])
                    response = self.delivery_stub.GetDeliveryStatus(request)
                else:
                    print(f"Method {method} not recognized for {service_name}")
                    return

            else:
                print(f"Service {service_name} not recognized")
                return

            print(f"Response from {service_name} -> {method}: {response}")

        except grpc.RpcError as e:
            print(f"gRPC Error: {e.code()} - {e.details()}")
        except Exception as e:
            print(f"Unexpected Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python3 client.py <service_name> <method> <json_data>")
        sys.exit(1)

    service_name = sys.argv[1]
    method = sys.argv[2]
    json_data = sys.argv[3]

    client = MicroserviceClient()
    client.run_command(service_name, method, json_data)
