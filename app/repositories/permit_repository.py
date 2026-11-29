from sqlalchemy import text
from app.db import get_db


def find_by_id(permit_id):
    row = get_db().execute(
        text("SELECT * FROM permit WHERE id = :permit_id"),
        {"permit_id": permit_id},
    ).fetchone()
    return dict(row._mapping) if row else None


def list_by_user(user_id):
    rows = get_db().execute(
        text(
            "SELECT id, user_id, license_plate, vehicle_label, zone, status "
            "FROM permit "
            "WHERE user_id = :user_id "
            "ORDER BY id DESC"
        ),
        {"user_id": user_id},
    ).fetchall()
    return [dict(row._mapping) for row in rows]


def list_pending():
    rows = get_db().execute(
        text(
            "SELECT p.id, p.user_id, u.email AS driver_email, "
            "       p.license_plate, p.vehicle_label, p.zone, p.status "
            "FROM permit p "
            "JOIN user u ON u.id = p.user_id "
            "WHERE p.status = 'pending' "
            "ORDER BY p.id ASC"
        )
    ).fetchall()
    return [dict(row._mapping) for row in rows]


def find_active_by_plate_and_zone(license_plate, zone):
    row = get_db().execute(
        text(
            "SELECT id, user_id, license_plate, vehicle_label, zone, status "
            "FROM permit "
            "WHERE UPPER(license_plate) = UPPER(:plate) "
            "  AND LOWER(zone) = LOWER(:zone) "
            "  AND status IN ('pending', 'approved')"
        ),
        {"plate": license_plate, "zone": zone},
    ).fetchone()
    return dict(row._mapping) if row else None


def create(user_id, license_plate, vehicle_label, zone, status="pending"):
    db = get_db()
    cur = db.execute(
        text(
            "INSERT INTO permit (user_id, license_plate, vehicle_label, zone, status) "
            "VALUES (:user_id, :license_plate, :vehicle_label, :zone, :status)"
        ),
        {
            "user_id": user_id,
            "license_plate": license_plate,
            "vehicle_label": vehicle_label,
            "zone": zone,
            "status": status,
        },
    )
    db.commit()
    return find_by_id(cur.lastrowid)


def update_status(permit_id, status):
    db = get_db()
    db.execute(
        text("UPDATE permit SET status = :status WHERE id = :permit_id"),
        {"permit_id": permit_id, "status": status},
    )
    db.commit()
    return find_by_id(permit_id)
