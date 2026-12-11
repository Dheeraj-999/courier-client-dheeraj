
import os

import requests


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
