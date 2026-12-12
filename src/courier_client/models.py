
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
# this class is for what we send to the fastship api to create a shipment
class ShipmentRequest:
    """Contains the information required to create a shipment."""

    order_id: str
    consignee: str
    phone: str
    pincode: str
    weight_g: int
    cod_amount: Decimal


@dataclass
#this classs will be the data which we recieve data from Fastship
class Shipment:
    """Represents the shipment created by the courier API."""

    shipment_id: str
    awb: str
    status: str
    eta: date

@dataclass #to track the shipment status
class Tracking:
    shipment_id: str
    awb: str
    status: str
    current_location: str
    eta: date

@dataclass #to do update
class AddressUpdateRequest:
    consignee: str
    phone: str
    pincode: str