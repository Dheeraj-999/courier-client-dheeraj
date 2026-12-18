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

---

## M2 – Authenticated Client Setup

### Objective

Created a reusable FastShip API client to manage authentication and HTTP configurations.

### Implementation

- Created the `FastShipClient` class.
- Configured Bearer token authentication.
- Added environment variable support using `FASTSHIP_TOKEN`.
- Implemented a reusable `requests.Session()`.
- Configured default HTTP headers.
- Added default request timeout configuration.

### Verification

Successfully verified client initialization, authentication headers, base URL, and timeout settings.

### Outcome

A reusable authenticated HTTP client ready for courier shipment operations.

---

---

## M3 – Create Shipment

### Objective

Implemented shipment creation functionality using the FastShip API client.

### Implementation

- Created `ShipmentRequest` dataclass to represent shipment input data.
- Created `Shipment` dataclass to represent shipment response data.
- Implemented `create_shipment()` method using HTTP POST.
- Added Bearer token authentication through the reusable session.
- Added Idempotency-Key header to prevent duplicate shipment creation.
- Converted COD amount to a JSON-compatible string.
- Converted ETA string into a Python `date` object.

### Verification

- Verified shipment request and response models.
- Executed `create_shipment()` using a simulated API response.
- Verified POST URL, request payload, and Idempotency-Key header.
- Confirmed successful conversion into a `Shipment` object.

### Outcome

The client can construct shipment creation requests and process courier API responses.

### M4 – Track Shipment

Implemented shipment tracking functionality using the FastShip API.

**Features:**

- Created `Tracking` dataclass to store shipment tracking details.
- Implemented `track_shipment()` method in `FastShipClient`.
- Used HTTP GET request to retrieve shipment information.
- Passed AWB number through the API URL.
- Handled server responses using JSON.
- Converted ETA string into Python `date` object.
- Exported `Tracking` model through `__init__.py`.

**Concepts Learned:**

- HTTP GET requests
- API response handling
- JSON to Python dictionary conversion
- Dataclasses
- Python date conversion
- # Package imports and exports

## M5 – Update and Cancel Shipment

Implemented shipment management operations in the Python client.

### Features

- Update shipment delivery details using a PUT request.
- Cancel an existing shipment using a DELETE request.
- Use AWB number to identify the shipment.
- Handle unsuccessful HTTP responses using `raise_for_status()`.

### Concepts Covered

- HTTP PUT and DELETE methods
- Updating JSON request payloads
- Handling API responses
- Reusing requests.Session

---

## M6 – Custom Exception Handling

Implemented custom exception handling to make the courier client easier to understand and manage when errors occur.

### Features

- Created a custom exception hierarchy using `CourierClientError`.
- Added specific exceptions for authentication, missing shipments, API failures, and network errors.
- Centralized HTTP response handling using `_handle_response()`.
- Centralized HTTP requests and network error handling using `_send_request()`.
- Used exception chaining (`raise ... from error`) to preserve original errors.

### Exception Hierarchy

```text
Exception
└── CourierClientError
    ├── AuthenticationError
    ├── ShipmentNotFoundError
    ├── APIError
    └── NetworkError
```

### Outcome

The client now provides clear, consistent, and reusable error handling across shipment creation, tracking, updating, and cancellation.

---

## M7 – Retries and Exponential Backoff

Implemented automatic retry handling to improve reliability when temporary network or server failures occur.

### Features

- Configurable maximum retry attempts.
- Exponential backoff between retry attempts.
- Retries for temporary HTTP errors (429, 502, 503, 504).
- Handles network errors and timeouts.
- Respects the server's `Retry-After` header when it provides a numeric delay.
- Prevents unsafe POST retries without an idempotency key.
- Retry functionality is implemented inside `client.py` (not a separate `retry.py` module) and is reused by all request methods through `_send_request()`.

### Outcome

The courier client can recover from temporary failures while avoiding unnecessary duplicate shipment creation.

---

## M8 – Logging

Implemented Python logging to record important events and errors throughout the courier client.

### Features

- Created a reusable module-level logger.
- Added logs for client initialization and HTTP requests.
- Recorded server response status codes.
- Logged retry attempts and backoff delays.
- Logged network failures and API errors.
- Added `NullHandler` to avoid forcing logging configuration on library users.

### Outcome

The courier client now provides better visibility into its internal operations, making debugging and troubleshooting easier.

---

## M9 – Command-Line Interface (CLI)

Implemented a command-line interface using Python's `argparse` module.

### Features

- Added shipment creation, tracking, and cancellation commands.
- Used subparsers to handle individual command arguments.
- Integrated CLI commands with the existing FastShipClient.
- Added environment-based API URL and authentication configuration.
- Generated unique idempotency keys for shipment creation.
- Added command-line error handling.
- Registered the `courier` executable through `pyproject.toml`.

### Outcome

Users can perform courier shipment operations directly from the terminal without writing separate Python scripts.

---

## M10 – Pagination Iterator

Implemented a pagination iterator to read large shipment collections page by page.

### What Pagination Is

Pagination splits a large API result into smaller pages. Instead of returning every shipment at once, the API returns one page of `items` and a `next_page` value that points to the next page.

### Why Pagination Is Needed

- Shipment lists can be very large.
- Loading every page into one list uses unnecessary memory.
- Pagination lets the client process shipments as they arrive.

### How `iter_shipments()` Works

`iter_shipments(status=None, page_size=100)` is a generator method on `FastShipClient`.

- It starts at the first page (`page=1`) and requests one page at a time through the existing `_send_request()` method.
- It passes `page_size` to the API and includes `status` only when a status filter is provided.
- It reads the `items` list from each response and converts each shipment dictionary into the existing `Shipment` dataclass.
- It yields each `Shipment` object one at a time.
- After a page is finished, it reads `next_page` from the response and fetches that next page.
- When `next_page` is `null` (`None` in Python), the generator stops.

### How `yield` Works in This Feature

`yield` turns `iter_shipments()` into a Python generator. Instead of building and returning a full list, the method pauses after each yielded shipment and resumes when the caller asks for the next one. This means the next API page is fetched only when iteration continues.

### How `next_page` Controls Pagination

- `next_page: 2` means there is another page to fetch.
- `next_page: null` means the current page is the last page.

### Why Lazy Pagination Reduces Memory Consumption

The generator keeps only the current response page and the current shipment being yielded. It does not accumulate all shipments from all pages in memory, so memory use stays bounded by the page size instead of growing with the total number of shipments.

### Expected Usage

```python
shipments = [
    shipment.awb
    for shipment in client.iter_shipments(
        status="IN_TRANSIT",
        page_size=2
    )
]

print(shipments)

# Expected:
# ['FS1', 'FS2', 'FS3']
```

### Notes

- Invalid `page_size` values are rejected with `ValueError`.
- Malformed pagination responses are reported as `APIError`.
- Pagination reuses the existing retry, timeout, authentication, and exception-handling behavior in `client.py`.

