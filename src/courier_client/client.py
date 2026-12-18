import logging
import os
import time
from datetime import date
from typing import Generator

import requests

from .exceptions import (
    APIError,
    AuthenticationError,
    NetworkError,
    ShipmentNotFoundError,
)
from .models import AddressUpdateRequest, Shipment, ShipmentRequest, Tracking

logger = logging.getLogger(__name__)


class FastShipClient:
    """Reusable client for communicating with the FastShip courier API."""

    RETRYABLE_STATUS_CODES = (429, 502, 503, 504)



    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        timeout: tuple[float, float] = (3.05, 10),
        max_retries: int = 3,
        backoff_factor: float = 0.5
    ) -> None:

        self.max_retries = max_retries
        self.backoff_factor = backoff_factor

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
        # headers.update makes a header ready for all requests.
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "courier-client/0.1.0"
        })
        logger.info("FastShip client initialized.")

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

    def iter_shipments(
        self,
        status: str | None = None,
        page_size: int = 100
    ) -> Generator[Shipment, None, None]:
        """Yield shipments one page at a time using the API's next_page value."""

        if not isinstance(page_size, int) or page_size < 1:
            raise ValueError("page_size must be a positive integer.")

        page = 1

        while True:
            params = {"page": page, "page_size": page_size}
            if status is not None:
                params["status"] = status

            response = self._send_request(
                "GET",
                f"{self.base_url}/shipments",
                params=params,
                timeout=self.timeout
            )

            self._handle_response(response)

            try:
                data = response.json()
            except ValueError as error:
                raise APIError("API response was not valid JSON.") from error

            if not isinstance(data, dict):
                raise APIError("API response must be a JSON object.")

            if "items" not in data or "next_page" not in data:
                raise APIError("API response is missing pagination fields.")

            items = data["items"]
            if not isinstance(items, list):
                raise APIError("API response items must be a list.")

            for item in items:
                if not isinstance(item, dict):
                    raise APIError("Shipment item must be a JSON object.")
                try:
                    yield Shipment(
                        shipment_id=item["shipment_id"],
                        awb=item["awb"],
                        status=item["status"],
                        eta=date.fromisoformat(item["eta"])
                    )
                except (KeyError, TypeError, ValueError) as error:
                    raise APIError("Shipment item is missing or has invalid fields.") from error

            next_page = data["next_page"]
            if next_page is None:
                return
            if not isinstance(next_page, int) or next_page < 1:
                raise APIError("API response next_page must be a positive integer or null.")

            page = next_page

#Common method to handle unsuccessful API responses
    def _handle_response(self, response):
        """Handle unsuccessful API responses."""

        if response.status_code in (401, 403):
            logger.error("Authentication failed. Status: %s", response.status_code)
            raise AuthenticationError("Authentication failed.")

        if response.status_code == 404:
            logger.warning("Shipment not found. Status: 404")
            raise ShipmentNotFoundError("Shipment not found.")

        if not response.ok:
            logger.error("API request failed. Status: %s", response.status_code)
            raise APIError(
                f"API request failed with status code {response.status_code}"
            )

        logger.info(
            "API request completed successfully. Status: %s",
            response.status_code
        )

#backoff_time method to calculate the waiting time before the next retry
    def _get_backoff_time(self, attempt: int) -> float:
        """Calculate the waiting time before the next retry."""

        return self.backoff_factor * (2 ** attempt)


#method to send HTTP requests and handle network errors
    
    def _send_request(self, method, url, **kwargs):
        """Send an HTTP request with retry handling."""

        is_retry_safe = (
            method.upper() != "POST"
            or bool(kwargs.get("headers", {}).get("Idempotency-Key"))
        )

        logger.info("Sending %s request to %s", method.upper(), url)


        for attempt in range(self.max_retries + 1):

            try:
                response = self.session.request(
                    method,
                    url,
                    **kwargs
                )

                logger.info("Received response with status code %s", response.status_code)

                # Return immediately if the response is successful
                # or its status code is not retryable.
                if (
                    response.status_code not in self.RETRYABLE_STATUS_CODES
                    or not is_retry_safe
                ):
                     return response
                
                # Stop if no retries are left.
                if attempt == self.max_retries:
                    logger.error("Maximum retries reached. Status: %s", response.status_code)
                    return response

                logger.warning(
                    "Retryable status %s received. Retry attempt %s of %s.",
                    response.status_code,
                    attempt + 1,
                    self.max_retries
                )

            except requests.exceptions.RequestException as error:
                logger.warning("Network request failed: %s", error)

                if attempt == self.max_retries or not is_retry_safe:
                    logger.error("Network request failed permanently: %s", error)
                    raise NetworkError(
                        "Request failed; retry limit reached or request is not safe to retry."
                    ) from error

            # Server told us to wait, or use exponential backoff.
            retry_after = self._get_retry_after(response)

            wait_time = (
                retry_after
                if retry_after is not None
                else self._get_backoff_time(attempt)
            )

            logger.info("Waiting %.2f seconds before retry.", wait_time)
            time.sleep(wait_time)


#from the server's Retry-After header, we can get the time to wait before retrying the request. If the header is not present, we use an exponential backoff strategy to calculate the wait time.
    def _get_retry_after(self, response) -> float | None:
        """Get retry delay from the server's Retry-After header."""

        retry_after = response.headers.get("Retry-After")

        if retry_after and retry_after.isdigit():
            return float(retry_after)

        return None