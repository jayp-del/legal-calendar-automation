import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class LoginTest(unittest.TestCase):

    VALID_EMAIL = "jayp@differenzsystem.com"
    VALID_PASSWORD = "Test@123"

    # ---- Visibility controls ----
    SLOW_MODE = True        # Set to False to run at full speed (e.g. in CI)
    STEP_DELAY = 1.5        # Seconds to pause between major actions
    TYPE_DELAY = 0.08       # Seconds between each character typed

    def setUp(self):
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.driver.get("https://calendar-staging.bpattorney.com/login")
        self.wait = WebDriverWait(self.driver, 10)

    def tearDown(self):
        # Always capture a screenshot so you have a record of the result,
        # even if the browser window closes before you can look at it.
        test_name = self._testMethodName
        try:
            self.driver.save_screenshot(f"{test_name}_result.png")
        except Exception as e:
            print(f"Could not save screenshot for {test_name}: {e}")

        if self.SLOW_MODE:
            time.sleep(3)  # give yourself a few seconds to look before it closes

        self.driver.quit()

    # -------------------------
    # Helpers
    # -------------------------

    def pause(self, seconds=None):
        """Pause execution so you can visually follow along (only in SLOW_MODE)."""
        if self.SLOW_MODE:
            time.sleep(seconds or self.STEP_DELAY)

    def type_slowly(self, element, text, delay=None):
        """Types character by character so input is visible on screen."""
        element.clear()
        for ch in text:
            element.send_keys(ch)
            if self.SLOW_MODE:
                time.sleep(delay or self.TYPE_DELAY)

    # Common login function

    def login(self, email, password):

        email_field = self.wait.until(
            EC.visibility_of_element_located((By.ID, "email"))
        )
        self.type_slowly(email_field, email)
        self.pause()

        password_field = self.wait.until(
            EC.visibility_of_element_located((By.ID, "password"))
        )
        self.type_slowly(password_field, password)
        self.pause()

        login_button = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
        )
        login_button.click()
        self.pause(2)  # let the page react before we check anything

        # Wait until login completes (success or failure)
        self.wait.until(
            lambda driver: (
                driver.current_url != "https://calendar-staging.bpattorney.com/login"
                or "login" in driver.current_url
            )
        )

    # -------------------------
    # Positive Test Case
    # -------------------------
    def test_valid_login(self):
        self.login(self.VALID_EMAIL, self.VALID_PASSWORD)

        # Wait for page to load after login
        self.wait.until(lambda driver: driver.current_url != "https://calendar-staging.bpattorney.com/login")

        # Verify login is successful
        self.assertNotEqual(
            self.driver.current_url,
            "https://calendar-staging.bpattorney.com/login"
        )

    # -------------------------
    # Negative Test Cases
    # -------------------------

    def test_invalid_email(self):
        self.login("wrong@differenzsystem.com", self.VALID_PASSWORD)

        self.assertIn("/login", self.driver.current_url)

    def test_invalid_password(self):
        self.login(self.VALID_EMAIL, "WrongPassword")

        self.assertIn("/login", self.driver.current_url)

    def test_invalid_credentials(self):
        self.login("wrong@differenzsystem.com", "WrongPassword")

        self.assertIn("/login", self.driver.current_url)

    def test_empty_email(self):
        self.login("", self.VALID_PASSWORD)

        self.assertIn("/login", self.driver.current_url)

    def test_empty_password(self):
        self.login(self.VALID_EMAIL, "")

        self.assertIn("/login", self.driver.current_url)

    def test_empty_fields(self):
        self.login("", "")

        self.assertIn("/login", self.driver.current_url)

    def test_uppercase_email(self):
        self.login("JAYP@DIFFERENZSYSTEM.COM", self.VALID_PASSWORD)

        self.assertIn("/login", self.driver.current_url)

    def test_uppercase_password(self):
        self.login(self.VALID_EMAIL, "TEST@123")

        self.assertIn("/login", self.driver.current_url)

    def test_email_spaces(self):
        self.login(" jayp@differenzsystem.com ", self.VALID_PASSWORD)

        self.assertIn("/login", self.driver.current_url)

    def test_password_spaces(self):
        self.login(self.VALID_EMAIL, " Test@123 ")

        self.assertIn("/login", self.driver.current_url)

    def test_special_characters(self):
        self.login("@#$%^", "@#$%^")

        self.assertIn("/login", self.driver.current_url)

    def test_sql_injection(self):
        self.login("' OR '1'='1", "' OR '1'='1")

        self.assertIn("/login", self.driver.current_url)

    def test_xss(self):
        self.login("<script>alert(1)</script>", "<script>alert(1)</script>")

        self.assertIn("/login", self.driver.current_url)


if __name__ == "__main__":
    unittest.main()