import os
import time
import requests
import pytest

BASE_URL = "https://automationexercise.com/api"

EMAIL = os.getenv("AE_EMAIL")
PASSWORD = os.getenv("AE_PASSWORD")


def check_response_time(start_time):
    response_time = time.perf_counter() - start_time
    assert response_time < 5, f"Response time too high: {response_time:.2f} seconds"


# TC-API-01: Get All Products List
def test_get_all_products():
    start = time.perf_counter()

    response = requests.get(BASE_URL + "/productsList", timeout=10)

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 200
    assert "products" in data
    assert isinstance(data["products"], list)


# TC-API-02: Get All Brands List
def test_get_all_brands():
    start = time.perf_counter()

    response = requests.get(BASE_URL + "/brandsList", timeout=10)

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 200
    assert "brands" in data
    assert isinstance(data["brands"], list)


# TC-API-03: Search Product with Valid Search Parameter
def test_search_product():
    start = time.perf_counter()

    response = requests.post(
        BASE_URL + "/searchProduct",
        data={"search_product": "top"},
        timeout=10
    )

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 200
    assert "products" in data
    assert isinstance(data["products"], list)


# TC-API-04: Search Product without Search Parameter
def test_search_product_without_parameter():
    start = time.perf_counter()

    response = requests.post(
        BASE_URL + "/searchProduct",
        timeout=10
    )

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 400
    assert "message" in data


# TC-API-05: Verify Login with Valid Credentials
def test_verify_login_valid():
    if not EMAIL or not PASSWORD:
        pytest.fail("Set AE_EMAIL and AE_PASSWORD environment variables first.")

    start = time.perf_counter()

    response = requests.post(
        BASE_URL + "/verifyLogin",
        data={
            "email": EMAIL,
            "password": PASSWORD
        },
        timeout=10
    )

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 200
    assert data["message"] == "User exists!"


# TC-API-06: Verify Login without Email
def test_verify_login_without_email():
    start = time.perf_counter()

    response = requests.post(
        BASE_URL + "/verifyLogin",
        data={"password": PASSWORD or "Test123"},
        timeout=10
    )

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 400
    assert "message" in data


# TC-API-07: Verify Login without Password
def test_verify_login_without_password():
    start = time.perf_counter()

    response = requests.post(
        BASE_URL + "/verifyLogin",
        data={"email": EMAIL or "test@example.com"},
        timeout=10
    )

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 400
    assert "message" in data


# TC-API-08: Verify Login using DELETE Method
def test_verify_login_delete_method():
    start = time.perf_counter()

    response = requests.delete(
        BASE_URL + "/verifyLogin",
        timeout=10
    )

    check_response_time(start)

    assert response.status_code == 200

    data = response.json()

    assert data["responseCode"] == 405
    assert "message" in data