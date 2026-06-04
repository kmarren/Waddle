# behavior test using Selenium to test login, interests quiz, and logout functionality in a Django web app

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import unittest

# Define a test class that inherits from unittest.TestCase
class AccountPageTest(unittest.TestCase):

     # Set up the test environment before each test method
    def setUp(self):
        self.driver = webdriver.Chrome()  # Start Chrome browser
        self.driver.get("https://waddle-poc-1262024-58e077e6543c.herokuapp.com/login")  # Navigate to login page

    # Main test method that logs in, opens the account modal, checks user info, and logs out
    def test_login_and_account_page(self):
        driver = self.driver

        # Fill in and submit the login form
        username_input = driver.find_element(By.NAME, "username")
        password_input = driver.find_element(By.NAME, "password")
        login_button = driver.find_element(By.XPATH, "//button[@type='submit']")

        username_input.send_keys("u49782")  
        password_input.send_keys("BK9X@iU,*st*7Rp") 
        login_button.click() 

        # Wait for the map to confirm successful login
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[@id='map']"))
        )

        # Open the account popup
        account_button = driver.find_element(By.XPATH, "//button[text()='Account']")
        account_button.click()

        # Wait for the popup to appear
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "account-modal"))
        )

        # Click on the "Take the interest quiz instead" link 
        quiz_link = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.LINK_TEXT, "🧠 Take the interest quiz instead"))
        )
        quiz_link.click()

        # Click the "Skip for now" button 
        skip_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "close-onboarding"))
        )
        skip_button.click() 

        # Close the account popup
        close_button = driver.find_element(By.XPATH, "//button[text()='Close']")
        close_button.click()

        # Wait until the account modal is no longer visible
        WebDriverWait(driver, 10).until(
            EC.invisibility_of_element_located((By.XPATH, "//div[@id='account-modal']"))
        )

        # Click the logout button
        logout_button = driver.find_element(By.XPATH, "//button[text()='Logout']")
        logout_button.click()

        # Verify that the login page reappears
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//button[@type='submit' and text()='Login']"))
            )
        except Exception as e:
            print("Error: Logout verification failed.") 
            print(e)
            self.fail("Logout verification failed.")

    # Clean up and close the browser after each test method 
    def tearDown(self):
        self.driver.quit()


if __name__ == "__main__":
    unittest.main()
