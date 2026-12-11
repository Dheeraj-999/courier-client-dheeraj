
import requests


# --------------------------------------------------
# 1. GET REQUEST
# --------------------------------------------------
# GET is used to retrieve information from a server.
# httpbin.org/get returns information about our request.

response = requests.get(
    "https://httpbin.org/get",
    timeout=5  # Wait maximum 5 seconds for the server response
)

# HTTP status code tells us whether the request succeeded.
print("Status Code:", response.status_code)

# response.json() converts the JSON response into a Python dictionary.
print("Response:", response.json())


# --------------------------------------------------
# 2. SENDING CUSTOM HTTP HEADERS
# --------------------------------------------------
# Headers provide additional information about our request.
# User-Agent identifies our application.
# Accept tells the server which response format we prefer.

headers = {
    "User-Agent": "courier-client/0.1.0",
    "Accept": "application/json"
}

response = requests.get(
    "https://httpbin.org/headers",
    headers=headers,  # Attach our custom headers to the request
    timeout=5
)

print("Status Code:", response.status_code)

# httpbin returns the headers it received from our application.
print("Received Headers:", response.json())


# --------------------------------------------------
# 3. POST REQUEST WITH JSON DATA
# --------------------------------------------------
# POST is used to send information to a server.
# Here, we are sending sample courier shipment details.

shipment_data = {
    "order_id": "ORD101",
    "consignee": "Dheeraj",
    "weight_g": 1500,
    "pincode": "600001"
}

response = requests.post(
    "https://httpbin.org/post",
    json=shipment_data,  # Converts the dictionary into JSON
    timeout=5
)

print("Status Code:", response.status_code)

# httpbin echoes the JSON data that we sent.
print("Sent JSON:", response.json()["json"])
