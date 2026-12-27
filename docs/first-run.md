# KingMart API – First Run Lab Report

## 1. Project Overview

This project implements a simple Python HTTP API for a fictional online store called KingMart.

The API provides endpoints for checking application health, retrieving available products, and creating and retrieving customer orders.

## 2. Environment

- Operating System: Ubuntu Linux (WSL)
- Programming Language: Python 3.14.4
- HTTP Server: Python BaseHTTPServer
- Local Host: 127.0.0.1
- Port: 8080
- Project Directory: `/home/chibueze/projects/kingmart`

## 3. Starting the Application

The application was started using:

```bash
python3 app.py
```

The API was hosted locally on port 8080.

## 4. API Testing and Results

### Test 1: Health Check

Command:

```bash
curl -i http://localhost:8080/health
```

Result:
- HTTP Status: 200 OK
- Response: `{"ok": true, "version": "v1"}`

The health endpoint confirmed that the application was running successfully.

### Test 2: Retrieve Products

Command:

```bash
curl -i http://localhost:8080/products
```

Result:
- HTTP Status: 200 OK
- Products returned:
  - Notebook: 499
  - Backpack: 2999
  - Pen: 125

The endpoint successfully returned the available products and their prices.

### Test 3: Create an Order

Command:

```bash
curl -i -d Pen http://localhost:8080/orders
```

Result:
- HTTP Status: 201 Created
- Response: `{"id": 6}`

The API successfully created a new order for the Pen product and returned its order ID.

### Test 4: Retrieve Orders

Command:

```bash
curl -i http://localhost:8080/orders
```

Result:
- HTTP Status: 200 OK
- Six orders were returned.
- All six orders contained the Pen product.

This confirmed that the order creation operation was reflected in the order retrieval endpoint.

### Test 5: Invalid Product Validation

Command:

```bash
curl -i -d Banana http://localhost:8080/orders
```

Result:
- HTTP Status: 400 Bad Request
- Response: `{"error": "unknown product"}`

The API correctly rejected an invalid product and returned an appropriate error response.

## 5. Server Logs and Monitoring

The server terminal displayed HTTP request logs for the health check, product retrieval, order creation, and invalid product request.

The logs confirmed successful processing of the requests and the expected HTTP response codes.

## 6. Issues Encountered

- A connection failure occurred when the API server was not running.
- The server was restarted using `python3 app.py`, after which the endpoint responded successfully.
- The application was stopped manually using `CTRL + C`.

These were operational observations rather than application failures.

## 7. Conclusion

The first-run testing confirmed that the KingMart API successfully handled health checks, product retrieval, order creation, and order retrieval.

Input validation was also tested successfully, with the API rejecting an unknown product using HTTP 400 Bad Request.

The application was successfully executed and tested locally within the Ubuntu WSL environment.
