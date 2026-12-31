from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

BASE_URL = "http://127.0.0.1:5000"

EMAIL = "seleniumtest123@gmail.com"
PASSWORD = "Test@12345"

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 10)

passed = 0
failed = 0


def test_result(test_name, condition):
    global passed, failed

    if condition:
        print(f"{test_name}: PASS")
        passed += 1
    else:
        print(f"{test_name}: FAIL")
        failed += 1


try:

    print("\n==============================================")
    print("       LEGALEASE SELENIUM TESTING")
    print("==============================================\n")

    # ------------------------------------------------
    # 1. OPEN REGISTER PAGE
    # ------------------------------------------------

    driver.get(BASE_URL + "/register")

    test_result(
        "1. Register Page Open",
        "/register" in driver.current_url
    )

    # ------------------------------------------------
    # 2. CHECK ALL REGISTER FIELDS
    # ------------------------------------------------

    fields = [
        "full_name",
        "email",
        "mobile",
        "dob",
        "city",
        "state",
        "password",
        "confirm_password"
    ]

    all_fields_present = True

    for field in fields:
        try:
            driver.find_element(By.NAME, field)
        except:
            all_fields_present = False

    test_result(
        "2. Registration Fields Present",
        all_fields_present
    )

    # ------------------------------------------------
    # 3. FILL REGISTRATION FORM
    # ------------------------------------------------

    driver.find_element(By.NAME, "full_name").send_keys(
        "Selenium Test User"
    )

    driver.find_element(By.NAME, "email").send_keys(
        EMAIL
    )

    driver.find_element(By.NAME, "mobile").send_keys(
        "9876543210"
    )

    driver.find_element(By.NAME, "dob").send_keys(
        "2000-01-15"
    )

    driver.find_element(By.NAME, "city").send_keys(
        "Sawantwadi"
    )

    driver.find_element(By.NAME, "state").send_keys(
        "Maharashtra"
    )

    driver.find_element(By.NAME, "password").send_keys(
        PASSWORD
    )

    driver.find_element(By.NAME, "confirm_password").send_keys(
        PASSWORD
    )

    test_result(
        "3. Registration Form Filled",
        True
    )

    # ------------------------------------------------
    # 4. SUBMIT REGISTRATION
    # ------------------------------------------------

    submit_button = driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit'], input[type='submit']"
    )

    submit_button.click()

    # Wait for page response
    wait.until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    print(
        "Registration Result URL:",
        driver.current_url
    )

    # ------------------------------------------------
    # 5. VERIFY ACTUAL REGISTRATION RESULT
    # ------------------------------------------------

    registration_success = (
        "/login" in driver.current_url
        or "/home" in driver.current_url
        or "/profile" in driver.current_url
    )

    test_result(
        "4. Registration Actually Successful",
        registration_success
    )

    # ------------------------------------------------
    # 6. LOGIN PAGE
    # ------------------------------------------------

    if "/login" not in driver.current_url:

        driver.get(BASE_URL + "/login")

    test_result(
        "5. Login Page Open",
        "/login" in driver.current_url
    )

    # ------------------------------------------------
    # 7. LOGIN FIELDS
    # ------------------------------------------------

    try:
        email_field = driver.find_element(
            By.NAME,
            "email"
        )

        password_field = driver.find_element(
            By.NAME,
            "password"
        )

        login_fields = True

    except:
        login_fields = False

    test_result(
        "6. Login Fields Present",
        login_fields
    )

    # ------------------------------------------------
    # 8. LOGIN
    # ------------------------------------------------

    if login_fields:

        email_field.clear()
        email_field.send_keys(EMAIL)

        password_field.clear()
        password_field.send_keys(PASSWORD)

        login_button = driver.find_element(
            By.CSS_SELECTOR,
            "button[type='submit'], input[type='submit']"
        )

        login_button.click()

        wait.until(
            lambda d: d.execute_script(
                "return document.readyState"
            ) == "complete"
        )

        print(
            "Login Result URL:",
            driver.current_url
        )

        login_success = (
            "/home" in driver.current_url
            or "/profile" in driver.current_url
            or "/dashboard" in driver.current_url
        )

        test_result(
            "7. Login Actually Successful",
            login_success
        )

    else:

        test_result(
            "7. Login Actually Successful",
            False
        )

    # ------------------------------------------------
    # FINAL RESULT
    # ------------------------------------------------

    print("\n==============================================")
    print("             TEST SUMMARY")
    print("==============================================")

    print("TOTAL TESTS :", passed + failed)
    print("PASSED      :", passed)
    print("FAILED      :", failed)

    print("==============================================")

    if failed == 0:
        print("ALL SELENIUM TESTS PASSED SUCCESSFULLY")
    else:
        print("SOME SELENIUM TESTS FAILED")

    print("==============================================\n")


except Exception as e:

    print("\nTEST EXECUTION ERROR:")
    print(e)


finally:

    driver.quit()
    print("Browser Closed.")