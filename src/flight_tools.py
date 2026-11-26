from datetime import date, time, timedelta
from decimal import Decimal
from typing import NamedTuple
from uuid import uuid4

from langchain_core.tools import tool


MOCK_CANCELLATION_FEE_RATE = Decimal("0.10")


class Flight(NamedTuple):
    id: str
    origin: str
    destination: str
    departure_date: date
    departure_time: time
    fare: int  # INR


class Booking(NamedTuple):
    booking_id: str
    name: str
    passport_number: str
    flight_id: str


class FlightRepository:
    def __init__(self):
        today = date.today()
        tomorrow = today + timedelta(days=1)
        flights = [
            Flight("FL001", "Chennai", "London", today, time(6, 30), 42000),
            Flight("FL002", "Chennai", "London", today, time(10, 15), 38500),
            Flight("FL003", "Chennai", "London", today, time(21, 45), 66500),
            Flight("FL004", "Chennai", "London", tomorrow, time(8, 0), 39500),
            Flight("FL005", "Chennai", "Leeds", today, time(7, 20), 47000),
            Flight("FL006", "Chennai", "Leeds", today, time(14, 30), 44500),
            Flight("FL007", "Chennai", "Leeds", tomorrow, time(9, 15), 49000),
            Flight("FL008", "Chennai", "Leeds", tomorrow, time(23, 0), 43000),
        ]
        self._flights: dict[str, Flight] = {flight.id: flight for flight in flights}
        # Mock allowances in kilograms, as (cabin, checked).
        self._baggage_allowances: dict[str, tuple[int, int]] = {
            "FL001": (7, 23),
            "FL002": (7, 15),
            "FL003": (10, 30),
            "FL004": (7, 23),
            "FL005": (7, 20),
            "FL006": (7, 15),
            "FL007": (7, 20),
            "FL008": (7, 23),
        }

    def __iter__(self):
        return iter(self._flights.values())

    def find(self, flight_id: str) -> Flight | None:
        return self._flights.get(flight_id)

    def baggage_allowance(self, flight_id: str) -> tuple[int, int] | None:
        return self._baggage_allowances.get(flight_id)


class BookingRepository:
    def __init__(self):
        self._bookings: dict[str, Booking] = {}

    def add(self, booking: Booking) -> None:
        self._bookings[booking.booking_id] = booking

    def find(self, booking_id: str) -> Booking | None:
        return self._bookings.get(booking_id)

    def for_flight(self, flight_id: str) -> list[Booking]:
        return [
            booking for booking in self._bookings.values()
            if booking.flight_id == flight_id
        ]

    def remove(self, booking_id: str) -> Booking | None:
        return self._bookings.pop(booking_id, None)

    def change_flight(self, booking_id: str, flight_id: str) -> bool:
        booking = self.find(booking_id)
        if booking is None:
            return False
        self._bookings[booking_id] = booking._replace(flight_id=flight_id)
        return True


flight_repository = FlightRepository()
booking_repository = BookingRepository()


@tool
def get_baggage_policy(flight_id: str) -> str:
    """Look up the cabin and checked baggage weight allowances for a flight ID."""
    flight_id = flight_id.strip().upper()
    allowance = flight_repository.baggage_allowance(flight_id)
    if allowance is None:
        return f"No baggage policy found for flight {flight_id}."

    cabin_kg, checked_kg = allowance
    return f"Flight {flight_id} includes {cabin_kg} kg cabin and {checked_kg} kg checked baggage."


@tool
def search_flight(
    origin: str,
    destination: str,
    departure_date: date | None = None,
    earliest_time: time | None = None,
    max_fare: int | None = None,
) -> list[Flight]:
    """Find flight records for a route, optionally by date, earliest time, and max fare in INR."""

    origin = origin.strip().casefold()
    destination = destination.strip().casefold()

    return [
        flight
        for flight in flight_repository
        if flight.origin.strip().casefold() == origin
        and flight.destination.strip().casefold() == destination
        and (departure_date is None or flight.departure_date == departure_date)
        and (earliest_time is None or flight.departure_time >= earliest_time)
        and (max_fare is None or flight.fare <= max_fare)
    ]


@tool
def create_booking(
    flight_id: str,
    name: str,
    passport_number: str,
) -> str:
    """Book a flight using the flight ID, passenger name, and passport number."""
    flight_id = flight_id.strip().upper()
    if flight_repository.find(flight_id) is None:
        return f"Flight {flight_id} was not found."

    booking_id = uuid4().hex
    booking_repository.add(Booking(booking_id, name, passport_number, flight_id))
    return f"{name}, your flight {flight_id} has been booked. Booking ID: {booking_id}."


@tool
def get_booking(flight_id: str) -> str:
    """List active bookings for a flight ID, including passenger names and booking IDs."""
    flight_id = flight_id.strip().upper()
    bookings = booking_repository.for_flight(flight_id)
    if not bookings:
        return f"No active bookings for flight {flight_id}."
    return "\n".join(
        f"Flight {flight_id}: {booking.name} (booking ID: {booking.booking_id})"
        for booking in bookings
    )


@tool
def get_cancellation_quote(booking_id: str = "") -> str:
    """Estimate the mock refund without canceling. Ask for the booking ID if it is missing."""
    booking_id = booking_id.strip().lower()
    if not booking_id:
        return "A booking ID is needed for a cancellation quote. Ask the user for their booking ID."

    booking = booking_repository.find(booking_id)
    if booking is None:
        return f"Active booking {booking_id} was not found."

    flight = flight_repository.find(booking.flight_id)
    if flight is None:
        return f"Flight {booking.flight_id} was not found."

    fee = flight.fare * MOCK_CANCELLATION_FEE_RATE
    refund = flight.fare - fee
    return (
        f"Cancellation quote for booking {booking_id} on flight {flight.id}. "
        f"Fare: INR {flight.fare:,.2f}. "
        f"Cancellation fee ({MOCK_CANCELLATION_FEE_RATE:.0%}): INR {fee:,.2f}. "
        f"Estimated refund: INR {refund:,.2f}."
    )


@tool
def cancel_booking(booking_id: str) -> str:
    """Cancel an active booking by its booking ID."""
    booking_id = booking_id.strip().lower()
    booking = booking_repository.remove(booking_id)
    if booking is None:
        return f"Active booking {booking_id} was not found."

    return f"Canceled booking {booking_id} for flight {booking.flight_id}."


@tool
def change_booking_flight(booking_id: str, new_flight_id: str) -> str:
    """Move an active mock booking to another flight while keeping its booking ID."""
    booking_id = booking_id.strip().lower()
    new_flight_id = new_flight_id.strip().upper()
    if flight_repository.find(new_flight_id) is None:
        return f"Flight {new_flight_id} was not found."
    if not booking_repository.change_flight(booking_id, new_flight_id):
        return f"Active booking {booking_id} was not found."

    return f"Booking {booking_id} is now on flight {new_flight_id}."
