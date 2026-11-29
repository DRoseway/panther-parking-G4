"""Story #3: As a student, I want to apply for a permit for a lot zone, so that I can park legally.

Acceptance criteria (one test each):
  AC1 Selecting a registered vehicle and valid zone creates a pending permit shown on My permits.
  AC2 Missing vehicle or zone is rejected with an error message.
  AC3 Duplicate active (pending/approved) permit for the same vehicle and zone is rejected.
  AC4 A user who is not logged in is redirected to /auth/login.
"""


def _register_sample_vehicle(client, plate="LGH2207"):
    client.post(
        "/vehicles/register",
        data={
            "license_plate": plate,
            "make": "Honda",
            "model": "Civic",
            "year": "2022",
            "color": "White",
        },
        follow_redirects=True,
    )


def test_permit_ac1_apply_creates_pending_permit(client, register_and_login):
    register_and_login()
    _register_sample_vehicle(client, "LGH2207")

    resp = client.post(
        "/permits/apply",
        data={"license_plate": "LGH2207", "zone": "Student"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"LGH2207" in resp.data
    assert b"Student" in resp.data
    assert b"pending" in resp.data.lower()


def test_permit_ac2_missing_vehicle_or_zone_rejected(client, register_and_login):
    register_and_login()
    _register_sample_vehicle(client, "PV1876")

    resp_no_zone = client.post(
        "/permits/apply",
        data={"license_plate": "PV1876", "zone": ""},
        follow_redirects=True,
    )
    assert resp_no_zone.status_code == 200
    assert b"required" in resp_no_zone.data.lower() or b"select" in resp_no_zone.data.lower()

    resp_no_vehicle = client.post(
        "/permits/apply",
        data={"license_plate": "", "zone": "Student"},
        follow_redirects=True,
    )
    assert resp_no_vehicle.status_code == 200
    assert b"required" in resp_no_vehicle.data.lower() or b"select" in resp_no_vehicle.data.lower()


def test_permit_ac3_duplicate_active_permit_rejected(client, register_and_login):
    register_and_login()
    _register_sample_vehicle(client, "DUPE999")

    client.post(
        "/permits/apply",
        data={"license_plate": "DUPE999", "zone": "Student"},
        follow_redirects=True,
    )
    resp = client.post(
        "/permits/apply",
        data={"license_plate": "DUPE999", "zone": "Student"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"A permit already exists for this vehicle in that zone." in resp.data


def test_permit_ac4_login_required(client):
    resp = client.get("/permits/")
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]
