
import argparse
import logging
import os
import sys
import uuid

from decimal import Decimal

from .client import FastShipClient
from .models import ShipmentRequest
from .exceptions import CourierClientError


# Configure logging for the CLI application.
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


def main():
    """Main entry point for the courier command-line application."""

    # Create the main argument parser.
    parser = argparse.ArgumentParser(
        description="FastShip Courier Client CLI"
    )

    # Create subcommands for different shipment operations.
    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # ---------------- TRACK COMMAND ----------------

    track_parser = subparsers.add_parser(
        "track",
        help="Track an existing shipment"
    )

    track_parser.add_argument(
        "awb",
        help="Shipment AWB number"
    )

    # ---------------- CANCEL COMMAND ----------------

    cancel_parser = subparsers.add_parser(
        "cancel",
        help="Cancel an existing shipment"
    )

    cancel_parser.add_argument(
        "awb",
        help="Shipment AWB number"
    )

    # ---------------- CREATE COMMAND ----------------

    create_parser = subparsers.add_parser(
        "create",
        help="Create a new shipment"
    )

    create_parser.add_argument(
        "--order-id",
        required=True,
        help="Order ID"
    )

    create_parser.add_argument(
        "--consignee",
        required=True,
        help="Consignee name"
    )

    create_parser.add_argument(
        "--phone",
        required=True,
        help="Consignee phone"
    )

    create_parser.add_argument(
        "--pincode",
        required=True,
        help="Delivery pincode"
    )

    create_parser.add_argument(
        "--weight-g",
        type=int,
        required=True,
        help="Shipment weight in grams"
    )

    create_parser.add_argument(
        "--cod-amount",
        default="0",
        help="Cash on delivery amount"
    )

    # Parse the command-line arguments.
    args = parser.parse_args()

    try:
        # Read API configuration from environment variables.
        client = FastShipClient(
            base_url=os.getenv(
                "FASTSHIP_BASE_URL",
                "https://api.fastship.example.com"
            )
        )

        # ---------------- EXECUTE COMMAND ----------------

        if args.command == "track":

            shipment = client.track_shipment(args.awb)

            print(f"Shipment ID: {shipment.shipment_id}")
            print(f"AWB: {shipment.awb}")
            print(f"Status: {shipment.status}")
            print(f"Current Location: {shipment.current_location}")
            print(f"ETA: {shipment.eta}")

        elif args.command == "cancel":

            client.cancel_shipment(args.awb)

            print(f"Shipment {args.awb} cancelled successfully.")

        elif args.command == "create":

            # Convert CLI arguments into a ShipmentRequest object.
            request = ShipmentRequest(
                order_id=args.order_id,
                consignee=args.consignee,
                phone=args.phone,
                pincode=args.pincode,
                weight_g=args.weight_g,
                cod_amount=Decimal(args.cod_amount)
            )

            # Generate a unique key to prevent duplicate creation.
            idempotency_key = str(uuid.uuid4())

            # Send the shipment creation request.
            shipment = client.create_shipment(
                request,
                idempotency_key=idempotency_key
            )

            print("Shipment created successfully!")
            print(f"Shipment ID: {shipment.shipment_id}")
            print(f"AWB: {shipment.awb}")
            print(f"Status: {shipment.status}")
            print(f"ETA: {shipment.eta}")

    except (CourierClientError, ValueError) as error:

        # Display application errors without a long traceback.
        logger.error("%s", error)
        sys.exit(1)


# Execute main() only when this file is run directly.
if __name__ == "__main__":
    main()
