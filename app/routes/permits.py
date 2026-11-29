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


def admin_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if getattr(g, "user", None) is None:
            return redirect(url_for("auth.login"))
        if g.user.get("role") != "admin":
            flash("Admin access is required to review permits.")
            return redirect(url_for("lots.index"))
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


@bp.route("/admin")
@admin_required
def admin_index():
    return render_template(
        "admin_permits.html",
        pending_permits=permit_service.get_pending_permits(),
    )


@bp.route("/admin/<int:permit_id>/approve", methods=("POST",))
@admin_required
def approve(permit_id):
    try:
        permit = permit_service.decide_permit(permit_id, "approved")
        flash(f"Approved permit for {permit['vehicle_label']} ({permit['zone']}).")
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("permits.admin_index"))


@bp.route("/admin/<int:permit_id>/reject", methods=("POST",))
@admin_required
def reject(permit_id):
    try:
        permit = permit_service.decide_permit(permit_id, "rejected")
        flash(f"Rejected permit for {permit['vehicle_label']} ({permit['zone']}).")
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("permits.admin_index"))
