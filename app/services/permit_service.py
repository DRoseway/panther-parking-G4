"""Business rules for student/driver parking permit applications."""
from ..repositories import permit_repository
from ..repositories.vehicle_repository import VehicleRepository

ALLOWED_ZONES = ("Student", "Faculty/Staff")


def available_zones():
    return list(ALLOWED_ZONES)


def get_user_permits(user_id):
    return permit_repository.list_by_user(user_id)


def apply_for_permit(user_id, license_plate, zone):
    clean_plate = (license_plate or "").strip().upper()
    clean_zone = (zone or "").strip()

    if not clean_plate:
        raise ValueError("Please select a registered vehicle.")
    if not clean_zone:
        raise ValueError("Please select a lot zone.")
    if clean_zone not in ALLOWED_ZONES:
        raise ValueError("Invalid parking zone selected.")

    user_vehicles = VehicleRepository.get_by_user_id(user_id)
    matched_vehicle = next(
        (v for v in user_vehicles if (v.license_plate or "").strip().upper() == clean_plate),
        None,
    )
    if matched_vehicle is None:
        raise ValueError("Selected vehicle was not found in your registered vehicles.")

    if permit_repository.find_active_by_plate_and_zone(clean_plate, clean_zone):
        raise ValueError("A permit already exists for this vehicle in that zone.")

    vehicle_label = f"{matched_vehicle.license_plate} ({matched_vehicle.make} {matched_vehicle.model})"
    return permit_repository.create(
        user_id=user_id,
        license_plate=matched_vehicle.license_plate,
        vehicle_label=vehicle_label,
        zone=clean_zone,
        status="pending",
    )
