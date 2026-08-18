from fastapi.testclient import TestClient

from main import app
from auth import create_token


client = TestClient(app)


# =========================
# TẠO TOKEN TEST
# =========================

admin_token = create_token(
    user_id=1,
    username="admin",
    role="admin"
)

user_token = create_token(
    user_id=2,
    username="student01",
    role="user"
)


# =========================
# TEST 1
# Token không có
# =========================

def test_no_token():

    response = client.get("/exams")

    assert response.status_code == 401


# =========================
# TEST 2
# Token sai
# =========================

def test_invalid_token():

    response = client.get(
        "/exams",
        headers={
            "Authorization": "Bearer abcxyz"
        }
    )

    assert response.status_code == 401


# =========================
# TEST 3
# User gọi API Admin
# =========================

def test_user_access_admin():

    response = client.get(
        "/admin/results",
        headers={
            "Authorization": f"Bearer {user_token}"
        }
    )

    assert response.status_code == 403


# =========================
# TEST 4
# Admin gọi API Admin
# =========================

def test_admin_access_admin():

    response = client.get(
        "/admin/results",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200


# =========================
# TEST 5
# User xem kết quả người khác
# =========================

def test_user_access_other_result():

    response = client.get(
        "/users/student02/results",
        headers={
            "Authorization": f"Bearer {user_token}"
        }
    )

    assert response.status_code == 403


# =========================
# TEST 6
# User xem kết quả của mình
# =========================

def test_user_access_own_result():

    response = client.get(
        "/users/student01/results",
        headers={
            "Authorization": f"Bearer {user_token}"
        }
    )

    # Có thể là 200 hoặc 404 nếu database chưa có user
    assert response.status_code in [200, 404]


# =========================
# TEST 7
# OPTIONS không cần JWT
# =========================

def test_options_without_token():

    response = client.options(
        "/admin/exams"
    )

    assert response.status_code != 401


# =========================
# TEST 8
# HEALTH công khai
# =========================

def test_health():

    response = client.get("/health")

    assert response.status_code == 200