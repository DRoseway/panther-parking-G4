from functools import wraps
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..services import permit_service
from ..services.vehicle_service import VehicleService

bp = Blueprint("permits", __name__, url_prefix="/permits")


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if getattr(g, "user", None) is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


@bp.route("/")
@login_required
def index():
    user_id = g.user["id"]
    return render_template(
        "permits.html",
        permits=permit_service.get_user_permits(user_id),
        vehicles=VehicleService.get_user_vehicles(user_id),
        zones=permit_service.available_zones(),
    )


@bp.route("/apply", methods=("POST",))
@login_required
def apply():
    user_id = g.user["id"]
    try:
        permit = permit_service.apply_for_permit(
            user_id=user_id,
            license_plate=request.form.get("license_plate"),
            zone=request.form.get("zone"),
        )
        flash(f"Permit application submitted for {permit['vehicle_label']} ({permit['zone']} - {permit['status']}).")
    except ValueError as e:
        flash(str(e))

    return redirect(url_for("permits.index"))
