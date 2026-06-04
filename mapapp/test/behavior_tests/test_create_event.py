# behavior test using Selenium to test login, map page and search, and logout functionality in a Django web app
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import unittest

# Define a test class that inherits from unittest.TestCase
class MapPageTest(unittest.TestCase):

    # Set up the test environment before each test method
    def setUp(self):
        self.driver = webdriver.Chrome()  # Start Chrome browser
        self.driver.get("https://waddle-poc-1262024-58e077e6543c.herokuapp.com/login")  # Navigate to login page

    # Main test method that logs in, opens the account modal, checks user info, and logs out
    def test_map_page(self):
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

        # Click the "Create Event" button
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "toggle-create-form"))
        ).click()

        # Input title 
        title_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "id_title"))
        )
        title_input.click() 
        title_input.send_keys("Test Event")


        # Input description
        description_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "id_popup_description"))
        )
        description_input.click()
        description_input.send_keys("Test description.")

        # Input date
        date_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "id_date"))
        )
        date_input.clear()
        date_input.send_keys("05-06-2025")
        date_input.send_keys(Keys.TAB)

        # Input time
        time_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "id_time"))
        )
        time_input.clear()
        time_input.send_keys("6PM to 9PM")

        # Input cost
        admission_cost_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "id_admission_cost"))
        )
        admission_cost_input.clear()
        admission_cost_input.send_keys("$5")

        # Click the 'Submit Event' button
        button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))  # Replace with the correct XPath if needed
        )
        button.click()

        # Click the logout button
        logout_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[text()='Logout']"))
        )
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