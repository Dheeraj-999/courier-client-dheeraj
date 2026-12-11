# M1 - HTTP Exploration

## Objective

Understand HTTP communication using Python's Requests library before developing the actual Courier Partner Integration Client.

## Technologies Used

- Python 3.13
- Requests
- REST API
- JSON
- HTTP

## Practical Implementation

Used [httpbin.org](https://httpbin.org/) as a testing server to explore HTTP requests and responses.

### 1. GET Request

- Used `requests.get()` to retrieve information from the server.
- Accessed the HTTP status code using `response.status_code`.
- Parsed the JSON response using `response.json()`.

### 2. HTTP Headers

- Learned how to send custom HTTP headers.
- Used `User-Agent` to identify the application.
- Used `Accept: application/json` to specify the preferred response format.
- Passed headers using the `headers` parameter.

### 3. POST Request with JSON

- Used `requests.post()` to send data to the server.
- Created shipment information using a Python dictionary.
- Sent JSON data using the `json` parameter.
- Retrieved the submitted data from the server response.

### Sample Shipment Data

```json
{
  "order_id": "ORD101",
  "consignee": "Dheeraj",
  "weight_g": 1500,
  "pincode": "600001"
}
```

## Endpoints Explored

| HTTP Method | Endpoint  | Purpose                      |
| ----------- | --------- | ---------------------------- |
| GET         | `/get`    | Retrieve request information |
| GET         | `/headers |
