class CourierClientError(Exception):
    """Base exception for all courier client errors."""

class AuthenticationError(CourierClientError):
    """Raised when authentication fails."""

class ShipmentNotFoundError(CourierClientError):
    """Raised when a shipment does not exist."""

class APIError(CourierClientError):
    """Raised when the API returns an unsuccessful response."""

class NetworkError(CourierClientError):
    """Raised when a network or connection error occurs."""

