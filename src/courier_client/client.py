
import os
from urllib import response
import requests
from .exceptions import (
    APIError,
    AuthenticationError,
    ShipmentNotFoundError,
    NetworkError
)

from datetime import date
from .models import AddressUpdateRequest, Shipment, ShipmentRequest, Tracking


class FastShipClient:
    """
    Reusable client for communicating with the FastShip courier API.
    """

    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        timeout: tuple[float, float] = (3.05, 10)
    ) -> None:

        # Store the API base URL without a trailing slash.
        self.base_url = base_url.rstrip("/")

        # Use the provided token or read it from the environment.
        self.token = token or os.getenv("FASTSHIP_TOKEN")

        # Authentication token is mandatory.
        if not self.token:
            raise ValueError("FastShip API token is required.")

        # Store the default request timeout.
        self.timeout = timeout

        # Create one reusable HTTP session.
        self.session = requests.Session()

        # Configure default headers for every request.
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "courier-client/0.1.0"
        })

    def create_shipment(
        self,
        request: ShipmentRequest,
        idempotency_key: str
    ) -> Shipment:
        """
        Create a shipment using the FastShip API.
        """

        # Step 1: Convert ShipmentRequest object into a dictionary.
        # This dictionary will be sent as JSON in the POST request.
        payload = {
            "order_id": request.order_id,
            "consignee": request.consignee,
            "phone": request.phone,
            "pincode": request.pincode,
            "weight_g": request.weight_g,
            "cod_amount": str(request.cod_amount)
        }

        # Step 2: Send POST request to the shipment endpoint.
        # Session automatically includes our default authentication headers.
        response = self._send_request(
            "POST",
            f"{self.base_url}/shipments",
            json=payload,
            headers={"Idempotency-Key": idempotency_key},
            timeout=self.timeout
        )

        # Step 3: Raise an exception if the server returns an error status.
        self._handle_response(response)


        # Step 4: Convert the server's JSON response into a Python dictionary.
        data = response.json()

        # Step 5: Convert the API response into a Shipment object.
        # The ETA string is converted into a Python date object.
        return Shipment(
            shipment_id=data["shipment_id"],
            awb=data["awb"],
            status=data["status"],
            eta=date.fromisoformat(data["eta"])
        )

    def track_shipment(self, awb: str) -> Tracking:
        """Track an existing shipment using its AWB number."""

        # Send GET request to fetch shipment tracking details.
        response = self._send_request(
            "GET",
            f"{self.base_url}/shipments/{awb}",
            timeout=self.timeout
        )

        # Raise an error if the API returns an unsuccessful status.
        self._handle_response(response)

        # Read the JSON response.
        data = response.json()

        # Convert the response into a Tracking object.
        return Tracking(
            shipment_id=data["shipment_id"],
            awb=data["awb"],
            status=data["status"],
            current_location=data["current_location"],
            eta=date.fromisoformat(data["eta"])
        )

    def update_shipment(
            self,
            awb: str,
            request: AddressUpdateRequest
        ) -> Tracking:
            """Update the delivery address of an existing shipment."""

            # Prepare updated address details.
            payload = {
                "consignee": request.consignee,
                "phone": request.phone,
                "pincode": request.pincode
            }

            # Send PUT request to update shipment details.
            response = self._send_request(
                "PUT",
                f"{self.base_url}/shipments/{awb}",
                json=payload,
                timeout=self.timeout
            )

            # Raise an error if the API returns an unsuccessful status.
            self._handle_response(response)

            # Read the JSON response.
            data = response.json()

            # Convert the response into a Tracking object.
            return Tracking(
                shipment_id=data["shipment_id"],
                awb=data["awb"],
                status=data["status"],
                current_location=data["current_location"],
                eta=date.fromisoformat(data["eta"])
            )

    def cancel_shipment(self, awb: str) -> None:
        """Cancel an existing shipment."""

        # Send DELETE request to cancel the shipment.
        response = self._send_request(
            "DELETE",
            f"{self.base_url}/shipments/{awb}",
            timeout=self.timeout
        )

        # Raise an error if the API returns an unsuccessful status.
        self._handle_response(response)

#Common method to handle unsuccessful API responses
    def _handle_response(self, response):
        """Handle unsuccessful API responses."""

        if response.status_code in (401, 403):
            raise AuthenticationError("Authentication failed.")

        if response.status_code == 404:
            raise ShipmentNotFoundError("Shipment not found.")

        if not response.ok:
            raise APIError(
                f"API request failed with status code {response.status_code}"
            )

    def _send_request(self, method, url, **kwargs): #handles network errors and sends HTTP requests
        """Send an HTTP request and handle network errors."""

        try:
            response = self.session.request(
                method,
                url,
                **kwargs
            )

            return response

        except requests.exceptions.Timeout as error:
            raise NetworkError("The request timed out.") from error

        except requests.exceptions.ConnectionError as error:
            raise NetworkError("Unable to connect to the courier server.") from error

        except requests.exceptions.RequestException as error:
            raise NetworkError(
                "An unexpected request error occurred."
            ) from error