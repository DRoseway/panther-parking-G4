"""Story #4: As an admin, I want to approve or reject permit applications, so that only eligible drivers get permits.

Acceptance criteria (one test each):
  AC1 An admin opening /permits/admin sees all pending permit applications with applicant email, vehicle, and zone.
  AC2 When an admin approves a pending permit, its status becomes approved and shows on the driver's /permits/ page.
  AC3 When an admin rejects a pending permit, its status becomes rejected and shows on the driver's /permits/ page.
  AC4 A non-admin driver trying to open /permits/admin or approve/reject is redirected away and the permit stays pending.
"""
from app.repositories import permit_repository, user_repository


def _submit_driver_permit(client, register_and_login, email="driver1@pvamu.edu", plate="KTX4410"):
    register_and_login(email=email, password="panthers123")
    client.post(
        "/vehicles/register",
        data={
            "license_plate": plate,
            "make": "Ford",
            "model": "Escape",
            "year": "2022",
            "color": "Blue",
        },
        follow_redirects=True,
    )
    client.post(
        "/permits/apply",
        data={"license_plate": plate, "zone": "Student"},
        follow_redirects=True,
    )
    client.get("/auth/logout")


def _login_as_admin(client, app, register_and_login, email="parking.office@pvamu.edu"):
    register_and_login(email=email, password="panthers123")
    with app.app_context():
        user_repository.set_role_by_email(email, "admin")


def test_story4_ac1_admin_sees_pending_permits(client, app, register_and_login):
    _submit_driver_permit(client, register_and_login, email="tlee@pvamu.edu", plate="KTX4410")
    _login_as_admin(client, app, register_and_login)

    resp = client.get("/permits/admin")
    assert resp.status_code == 200
    assert b"tlee@pvamu.edu" in resp.data
    assert b"KTX4410" in resp.data
    assert b"Student" in resp.data


def test_story4_ac2_admin_approves_permit(client, app, register_and_login):
    _submit_driver_permit(client, register_and_login, email="jsmith@pvamu.edu", plate="PV1876")
    _login_as_admin(client, app, register_and_login)

    with app.app_context():
        pending = permit_repository.list_pending()
        assert len(pending) == 1
        permit_id = pending[0]["id"]

    resp = client.post(f"/permits/admin/{permit_id}/approve", follow_redirects=True)
    assert resp.status_code == 200

    # Log back in as driver and confirm status is approved
    client.get("/auth/logout")
    client.post("/auth/login", data={"email": "jsmith@pvamu.edu", "password": "panthers123"})
    driver_page = client.get("/permits/")
    assert b"approved" in driver_page.data.lower()


def test_story4_ac3_admin_rejects_permit(client, app, register_and_login):
    _submit_driver_permit(client, register_and_login, email="driver2@pvamu.edu", plate="REJ2026")
    _login_as_admin(client, app, register_and_login)

    with app.app_context():
        pending = permit_repository.list_pending()
        assert len(pending) == 1
        permit_id = pending[0]["id"]

    resp = client.post(f"/permits/admin/{permit_id}/reject", follow_redirects=True)
    assert resp.status_code == 200

    # Log back in as driver and confirm status is rejected
    client.get("/auth/logout")
    client.post("/auth/login", data={"email": "driver2@pvamu.edu", "password": "panthers123"})
    driver_page = client.get("/permits/")
    assert b"rejected" in driver_page.data.lower()


def test_story4_ac4_non_admin_blocked_and_permit_stays_pending(client, app, register_and_login):
    _submit_driver_permit(client, register_and_login, email="student@pvamu.edu", plate="DRV999")

    # Log in as regular driver (role='driver')
    client.post("/auth/login", data={"email": "student@pvamu.edu", "password": "panthers123"})

    with app.app_context():
        pending = permit_repository.list_pending()
        assert len(pending) == 1
        permit_id = pending[0]["id"]

    get_resp = client.get("/permits/admin")
    assert get_resp.status_code == 302

    post_resp = client.post(f"/permits/admin/{permit_id}/approve")
    assert post_resp.status_code == 302

    with app.app_context():
        still_pending = permit_repository.list_pending()
        assert len(still_pending) == 1
        assert still_pending[0]["status"] == "pending"
