# Inspired Food Company

Inspired Food Company is a microservices-based food ordering and delivery platform
designed to demonstrate scalable system design, service isolation, and
gRPC-based inter-service communication.

The system is containerized using Docker Compose and follows microservices best
practices such as database-per-service and clear API boundaries.

---

## Overview

The platform is composed of independent services, each responsible for a
specific business capability:

- **Restaurant Service** – Manages restaurants and menus
- **Order Service** – Handles order creation and lifecycle tracking
- **Payment Service** – Processes payments and refunds
- **Delivery Service** – Assigns and tracks deliveries
- **Datastore Service** – Stores and retrieves menu items
- **Redis** – Used for caching and temporary service data

All services communicate **exclusively via gRPC**, ensuring loose coupling
and strong service boundaries.

---

## Architecture Highlights

### Database per Service

Each microservice owns its own SQLite database, enforcing strict data ownership
and preventing direct database sharing between services:

- Order Service → `orders.db`
- Restaurant Service → `restaurants.db`
- Datastore Service → `items.db`
- Payment Service → `payments.db`
- Delivery Service → `deliveries.db`

**Why this approach?**
- Prevents tight coupling between services
- Encourages well-defined APIs
- Improves scalability and fault isolation
- Aligns with real-world microservices architectures

---

## Service Ports

Each service runs on a dedicated port:

- Restaurant Service → **50051**
- Order Service → **50052**
- Payment Service → **50053**
- Delivery Service → **50054**
- Datastore Service → **50055**

---

## Running the System

### Build and Start All Services
```bash
docker-compose up --build
```

### Start Services (already built)
```bash
docker-compose up
```

### Stop All Services
```bash
docker-compose down
```

### Remove Orphaned Containers
```bash
docker-compose down --remove-orphans
```

### Rebuild a Specific Service
```bash
docker-compose build <service-name>
```

### View Logs
```bash
docker-compose logs -f
docker-compose logs -f <service-name>
```

### Restart a Service
```bash
docker-compose restart <service-name>
```

---

## Testing

### System-Level Tests

Two shell scripts are provided to test the system:

- **Test all services individually**
```bash
./test_all.sh
```

- **Test full order lifecycle (end-to-end flow)**
```bash
./test_scenario.sh
```

### Unit Tests

Each service includes unit tests that can be run independently:

```bash
python3 test_datastore_service.py
python3 test_delivery_service.py
python3 test_order_service.py
python3 test_payment_service.py
```

---

## Notes

- The project focuses on **architecture, service interaction, and reliability**
  rather than UI development.
- The system is designed to be easily extended with additional services
  (e.g. promotions, user accounts, notifications).

---

## Author

Mohammed Al Hajri
