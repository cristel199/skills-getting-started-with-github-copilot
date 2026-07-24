import copy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def reset_activities():
    original_state = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_state)


client = TestClient(app)


def test_duplicate_signup_is_rejected():
    # Preparar
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"

    # Actuar
    first_response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )
    second_response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Afirmar
    assert first_response.status_code == 200
    assert second_response.status_code == 400
    assert "already signed up" in second_response.json()["detail"].lower()
    assert activities[activity_name]["participants"].count(email) == 1


def test_remove_participant():
    # Preparar
    activity_name = "Chess Club"
    email = "michael@mergington.edu"

    # Actuar
    response = client.delete(
        f"/activities/{activity_name}/participants",
        params={"email": email},
    )
    missing_response = client.delete(
        f"/activities/{activity_name}/participants",
        params={"email": email},
    )

    # Afirmar
    assert response.status_code == 200
    assert email not in activities[activity_name]["participants"]
    assert "Removed" in response.json()["message"]
    assert missing_response.status_code == 404
    assert "Participant not found" in missing_response.json()["detail"]
