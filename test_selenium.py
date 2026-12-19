import os
import time
import uuid
import csv
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


URL = "https://automationexercise.com"
EMAIL = os.getenv("AE_EMAIL")
PASSWORD = os.getenv("AE_PASSWORD")


# BROWSER FIXTURE
@pytest.fixture
def driver(tmp_path):
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")

    options.add_experimental_option(
        "prefs",
        {
            "download.default_directory": str(tmp_path),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True
        }
    )

    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(60)

    yield browser

    browser.quit()


# WAIT AND CLICK HELPERS
def wait(driver, by, value, seconds=30):
    return WebDriverWait(driver, seconds).until(
        EC.visibility_of_element_located((by, value))
    )


def click(driver, by, value):
    element = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((by, value))
    )
    element.click()


def new_email():
    return "test" + uuid.uuid4().hex[:8] + "@gmail.com"


def open_login(driver):
    driver.get(URL)
    click(driver, By.LINK_TEXT, "Signup / Login")


def login(driver, email=None, password=None):
    open_login(driver)

    wait(
        driver, By.CSS_SELECTOR, "[data-qa='login-email']"
    ).send_keys(email if email is not None else EMAIL)

    driver.find_element(
        By.CSS_SELECTOR, "[data-qa='login-password']"
    ).send_keys(password if password is not None else PASSWORD)

    click(driver, By.CSS_SELECTOR, "[data-qa='login-button']")


# REGISTRATION HELPER
def register(driver, invalid=False):
    email = new_email()

    open_login(driver)

    wait(
        driver, By.CSS_SELECTOR, "[data-qa='signup-name']"
    ).send_keys("Test User")

    driver.find_element(
        By.CSS_SELECTOR, "[data-qa='signup-email']"
    ).send_keys(email)

    signup_button = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "[data-qa='signup-button']")
        )
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        signup_button
    )

    driver.execute_script("arguments[0].click();", signup_button)

    wait(driver, By.ID, "id_gender1").click()

    driver.find_element(By.ID, "password").send_keys("Test@12345")

    Select(driver.find_element(By.ID, "days")).select_by_value("10")
    Select(driver.find_element(By.ID, "months")).select_by_value("5")
    Select(driver.find_element(By.ID, "years")).select_by_value("1998")

    driver.find_element(By.ID, "first_name").send_keys("Test")
    driver.find_element(By.ID, "last_name").send_keys("User")
    driver.find_element(By.ID, "company").send_keys("Test Company")

    if invalid:
        driver.find_element(By.ID, "address1").send_keys("ABC")
        driver.find_element(By.ID, "state").send_keys("ABC")
        driver.find_element(By.ID, "city").send_keys("ABC")
        driver.find_element(By.ID, "zipcode").send_keys("12345")
        driver.find_element(By.ID, "mobile_number").send_keys("ABC")
    else:
        driver.find_element(By.ID, "address1").send_keys("Street 1")
        driver.find_element(By.ID, "state").send_keys("Punjab")
        driver.find_element(By.ID, "city").send_keys("Rawalpindi")
        driver.find_element(By.ID, "zipcode").send_keys("46000")
        driver.find_element(By.ID, "mobile_number").send_keys("03001234567")

    Select(
        driver.find_element(By.ID, "country")
    ).select_by_visible_text("India")

    click(driver, By.CSS_SELECTOR, "[data-qa='create-account']")

    if invalid:
        return email

    wait(
        driver,
        By.XPATH,
        "//*[contains(translate(text(),'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),'ACCOUNT')]"
    )

    return email


# PRODUCT AND CART HELPERS
def add_product(driver):
    driver.get(URL + "/products")

    product_button = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, ".productinfo a.add-to-cart")
        )
    )

    driver.execute_script(
        "arguments[0].click();", product_button
    )

    try:
        continue_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(text(),'Continue Shopping')]")
            )
        )
        continue_button.click()
    except Exception:
        pass


def checkout(driver):
    driver.get(URL + "/view_cart")

    click(
        driver,
        By.XPATH,
        "//a[contains(text(),'Proceed To Checkout')]"
    )

    wait(driver, By.XPATH, "//*[contains(text(),'Address Details')]")


def place_order(driver):
    checkout(driver)

    wait(driver, By.NAME, "message").send_keys("Test order")

    click(
        driver,
        By.XPATH,
        "//a[contains(text(),'Place Order')]"
    )

    wait(driver, By.NAME, "name_on_card")


def payment(driver, invalid=False):
    wait(driver, By.NAME, "name_on_card").send_keys("Test User")

    if invalid:
        driver.find_element(
            By.NAME, "card_number"
        ).send_keys("ABC123")

        driver.find_element(
            By.NAME, "cvc"
        ).send_keys("ABC")

        driver.find_element(
            By.NAME, "expiry_month"
        ).send_keys("15")

        driver.find_element(
            By.NAME, "expiry_year"
        ).send_keys("2020")

    else:
        driver.find_element(
            By.NAME, "card_number"
        ).send_keys("4111111111111111")

        driver.find_element(
            By.NAME, "cvc"
        ).send_keys("123")

        driver.find_element(
            By.NAME, "expiry_month"
        ).send_keys("12")

        driver.find_element(
            By.NAME, "expiry_year"
        ).send_keys("2028")

    click(driver, By.ID, "submit")


# TC-01: Login with valid credentials
def test_01_valid_login(driver):
    assert EMAIL and PASSWORD, "Set AE_EMAIL and AE_PASSWORD first"

    login(driver)

    wait(driver, By.XPATH, "//*[contains(text(),'Logged in as')]")
    assert "Logged in as" in driver.page_source


# TC-02: Login with invalid password
def test_02_invalid_password(driver):
    login(driver, EMAIL, "WrongPassword123")

    wait(
        driver,
        By.XPATH,
        "//*[contains(text(),'Your email or password is incorrect!')]"
    )

    assert "Your email or password is incorrect!" in driver.page_source


# TC-03: Login with unregistered email
def test_03_unregistered_email(driver):
    unknown_email = "unknown" + uuid.uuid4().hex[:6] + "@gmail.com"

    login(driver, unknown_email, "Wrong123")

    wait(
        driver,
        By.XPATH,
        "//*[contains(text(),'Your email or password is incorrect!')]"
    )

    assert "Your email or password is incorrect!" in driver.page_source


# TC-04: Login with empty fields
def test_04_empty_login(driver):
    open_login(driver)

    email = driver.find_element(
        By.CSS_SELECTOR, "[data-qa='login-email']"
    )

    password = driver.find_element(
        By.CSS_SELECTOR, "[data-qa='login-password']"
    )

    assert email.get_attribute("required") is not None
    assert password.get_attribute("required") is not None



# TC-05: Registration with valid details
def test_05_valid_registration(driver):
    email = new_email()

    open_login(driver)

    wait(driver, By.CSS_SELECTOR, "[data-qa='signup-name']").send_keys("Test User")
    driver.find_element(By.CSS_SELECTOR, "[data-qa='signup-email']").send_keys(email)

    click(driver, By.CSS_SELECTOR, "[data-qa='signup-button']")

    wait(driver, By.ID, "id_gender1").click()
    driver.find_element(By.ID, "password").send_keys("Test@12345")

    Select(driver.find_element(By.ID, "days")).select_by_value("10")
    Select(driver.find_element(By.ID, "months")).select_by_value("5")
    Select(driver.find_element(By.ID, "years")).select_by_value("1998")

    driver.find_element(By.ID, "first_name").send_keys("Test")
    driver.find_element(By.ID, "last_name").send_keys("User")
    driver.find_element(By.ID, "company").send_keys("Test Company")
    driver.find_element(By.ID, "address1").send_keys("Street 1")
    driver.find_element(By.ID, "state").send_keys("Punjab")
    driver.find_element(By.ID, "city").send_keys("Rawalpindi")
    driver.find_element(By.ID, "zipcode").send_keys("46000")
    driver.find_element(By.ID, "mobile_number").send_keys("03001234567")

    Select(driver.find_element(By.ID, "country")).select_by_visible_text("India")

    click(driver, By.CSS_SELECTOR, "[data-qa='create-account']")

    # PASS as soon as Account Created message appears
    WebDriverWait(driver, 60).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h2[contains(., 'Account Created!')]")
        )
    )

    assert "Account Created!" in driver.page_source


# TC-06: Registration with already registered email
def test_06_existing_email(driver):
    open_login(driver)

    wait(
        driver, By.CSS_SELECTOR, "[data-qa='signup-name']"
    ).send_keys("Test User")

    driver.find_element(
        By.CSS_SELECTOR, "[data-qa='signup-email']"
    ).send_keys(EMAIL)

    click(driver, By.CSS_SELECTOR, "[data-qa='signup-button']")

    wait(
        driver,
        By.XPATH,
        "//*[contains(text(),'Email Address already exist!')]"
    )

    assert "Email Address already exist!" in driver.page_source


# TC-07: Registration with invalid address and mobile number
def test_07_invalid_registration_details(driver):
    register(driver, invalid=True)

    WebDriverWait(driver, 60).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h2[contains(., 'Account Created!')]")
        )
    )

    assert False, (
        "BUG: Website accepted invalid address and mobile number "
        "and created an account."
    )


# TC-08: Products page displays products
def test_08_products_page(driver):
    driver.get(URL + "/products")

    products = WebDriverWait(driver, 30).until(
        EC.visibility_of_all_elements_located(
            (By.CSS_SELECTOR, ".product-image-wrapper")
        )
    )

    assert len(products) > 0


# TC-09: Product search
def test_09_product_search(driver):
    driver.get(URL + "/products")

    wait(driver, By.ID, "search_product").send_keys("top")

    click(driver, By.ID, "submit_search")

    WebDriverWait(driver, 30).until(
        lambda d: "search=top" in d.current_url.lower()
    )

    products = driver.find_elements(
        By.CSS_SELECTOR, ".product-image-wrapper"
    )

    assert len(products) > 0


# TC-10: Checkout with empty cart
def test_10_empty_cart(driver):
    driver.get(URL + "/view_cart")

    wait(driver, By.XPATH, "//*[contains(text(),'Shopping Cart')]")

    assert len(
        driver.find_elements(By.CSS_SELECTOR, ".cart_quantity")
    ) == 0


# TC-11: Add product to cart
def test_11_add_product(driver):
    add_product(driver)

    driver.get(URL + "/view_cart")

    rows = WebDriverWait(driver, 30).until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, ".cart_quantity")
        )
    )

    assert len(rows) > 0


# TC-12: Update product quantity
def test_12_update_quantity(driver):
    driver.get(URL + "/product_details/1")

    quantity = wait(driver, By.ID, "quantity")

    quantity.clear()
    quantity.send_keys("4")

    click(driver, By.CSS_SELECTOR, "button.cart")

    WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//button[contains(text(),'Continue Shopping')]")
        )
    )

    driver.get(URL + "/view_cart")

    quantity_text = wait(
        driver, By.CSS_SELECTOR, ".cart_quantity button"
    )

    assert quantity_text.text.strip() == "4"


# TC-13: Remove product from cart
def test_13_remove_product(driver):
    add_product(driver)

    driver.get(URL + "/view_cart")

    click(driver, By.CSS_SELECTOR, ".cart_quantity_delete")

    WebDriverWait(driver, 30).until(
        lambda d: len(
            d.find_elements(By.CSS_SELECTOR, ".cart_quantity")
        ) == 0
    )

    assert len(
        driver.find_elements(By.CSS_SELECTOR, ".cart_quantity")
    ) == 0


# TC-14: Contact Us form
def test_14_contact_form(driver):
    driver.get(URL + "/contact_us")

    wait(driver, By.NAME, "name").send_keys("Test User")
    driver.find_element(By.NAME, "email").send_keys(new_email())
    driver.find_element(By.NAME, "subject").send_keys("Testing Contact Form")
    driver.find_element(By.ID, "message").send_keys(
        "This is a test message."
    )

    click(driver, By.NAME, "submit")

    try:
        driver.switch_to.alert.accept()
    except Exception:
        pass

    wait(
        driver,
        By.XPATH,
        "//*[contains(text(),'Success! Your details have been submitted successfully.')]"
    )

    assert "Success!" in driver.page_source

# TC-15: Payment with invalid card details
def test_15_invalid_payment(driver):
    assert EMAIL and PASSWORD, "Set AE_EMAIL and AE_PASSWORD first"

    login(driver)

    add_product(driver)

    place_order(driver)

    payment(driver, invalid=True)

    WebDriverWait(driver, 15).until(
        lambda d: (
            "ORDER PLACED" in d.page_source.upper()
            or "PAYMENT" in d.page_source.upper()
        )
    )

    assert "ORDER PLACED" not in driver.page_source.upper(), (
        "BUG: Website accepted invalid card details and completed the order."
    )


# CSV DATA-DRIVEN TESTING

def read_test_data():
    with open("test_data.csv", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


@pytest.mark.parametrize("data", read_test_data())
def test_login_data_driven(driver, data):

    driver.get(URL)

    click(driver, By.LINK_TEXT, "Signup / Login")

    email = wait(
        driver, By.CSS_SELECTOR, "[data-qa='login-email']"
    )

    password = wait(
        driver, By.CSS_SELECTOR, "[data-qa='login-password']"
    )

    email.send_keys(data["email"])
    password.send_keys(data["password"])

    click(driver, By.CSS_SELECTOR, "[data-qa='login-button']")

    wait(
        driver, By.XPATH, "//*[contains(text(),'Logged in as')]"
    )

    assert "Logged in as" in driver.page_source