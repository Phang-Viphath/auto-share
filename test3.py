import os
import logging
import traceback
from tkinter import Tk, Label, Entry, Button, messagebox, BooleanVar
from tkinter import ttk
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from urllib.parse import urlparse
from webdriver_manager.chrome import ChromeDriverManager

# Setup logging
logging.basicConfig(filename="tool_log.txt", level=logging.INFO, format="%(asctime)s - %(message)s")

# File to store account information
ACCOUNT_FILE = "account_info.txt"

def validate_url(url):
    """Validate the given URL."""
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and parsed.netloc

def save_account(email, password):
    """Save email and password to a file."""
    try:
        with open(ACCOUNT_FILE, "w") as file:
            file.write(f"{email}\n{password}")
        messagebox.showinfo("Saved", "Account information saved successfully!")
    except Exception as e:
        logging.error(f"Error saving account: {e}")
        messagebox.showerror("Error", "Failed to save account information.")

def load_account():
    """Load email and password from the file."""
    if os.path.exists(ACCOUNT_FILE):
        try:
            with open(ACCOUNT_FILE, "r") as file:
                lines = file.readlines()
                if len(lines) >= 2:
                    return lines[0].strip(), lines[1].strip()
        except Exception as e:
            logging.error(f"Error loading account: {e}")
    return None, None

def facebook_share(share_link, email, password, headless=False):
    """Automate Facebook post sharing."""
    try:
        # ChromeDriver setup
        options = webdriver.ChromeOptions()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--remote-allow-origins=*")
        options.add_argument("--start-maximized")
        if headless:
            options.add_argument("--headless")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

        # Open Facebook login page
        driver.get("https://www.facebook.com/")
        logging.info("Opened Facebook login page.")

        # Log in to Facebook
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "email"))
        ).send_keys(email)

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "pass"))
        ).send_keys(password)

        WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.NAME, "login"))
        ).click()

        logging.info("Logged in to Facebook. Waiting for the homepage to load...")
        WebDriverWait(driver, 15).until(
            EC.url_contains("facebook.com")
        )

        # Navigate to the post link
        if not validate_url(share_link):
            raise ValueError("Invalid Facebook URL.")
        driver.get(share_link)
        logging.info(f"Navigated to: {share_link}")

        # Debug Screenshot
        driver.save_screenshot("debug_navigation.png")

        # Click the "Share" button
        share_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, "//div[contains(@aria-label, 'Share')]"))
        )
        share_button.click()
        logging.info("Clicked the Share button.")

        # Click the "Post" button in the dialog
        post_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'Share Now')]"))
        )
        post_button.click()
        logging.info("Clicked the Post button.")

        messagebox.showinfo("Success", "Post shared successfully!")
    except TimeoutException:
        logging.error("Timeout while waiting for elements.")
        messagebox.showerror("Error", "Operation timed out. Please check your connection and try again.")
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        logging.error(f"Traceback: {traceback.format_exc()}")
        messagebox.showerror("Error", f"An error occurred: {str(e)}")
    finally:
        if 'driver' in locals():
            driver.quit()

def run_share():
    """Run the Facebook share automation."""
    email = email_entry.get()
    password = password_entry.get()
    share_link = link_entry.get()
    headless = headless_var.get()

    if not email or not password or not share_link:
        messagebox.showwarning("Input Error", "Please fill in all fields.")
        return

    # Validate URL
    if not validate_url(share_link):
        messagebox.showerror("Invalid URL", "Please enter a valid URL starting with http:// or https://")
        return

    facebook_share(share_link, email, password, headless)

def save_credentials():
    """Save entered credentials to a file."""
    email = email_entry.get()
    password = password_entry.get()

    if not email or not password:
        messagebox.showwarning("Input Error", "Please fill in both email and password to save.")
        return

    save_account(email, password)

def load_credentials():
    """Load credentials from the file and fill in the fields."""
    email, password = load_account()
    if email and password:
        email_entry.delete(0, "end")
        password_entry.delete(0, "end")
        email_entry.insert(0, email)
        password_entry.insert(0, password)
        messagebox.showinfo("Loaded", "Account information loaded successfully!")
    else:
        messagebox.showwarning("Not Found", "No saved account information found.")

# Create the GUI
root = Tk()
root.title("Facebook Auto-Share Tool")

# UI Elements
Label(root, text="Facebook Email:").grid(row=0, column=0, padx=10, pady=10)
email_entry = Entry(root, width=40)
email_entry.grid(row=0, column=1, padx=10, pady=10)

Label(root, text="Facebook Password:").grid(row=1, column=0, padx=10, pady=10)
password_entry = Entry(root, width=40, show="*")
password_entry.grid(row=1, column=1, padx=10, pady=10)

Label(root, text="Post Link:").grid(row=2, column=0, padx=10, pady=10)
link_entry = Entry(root, width=40)
link_entry.grid(row=2, column=1, padx=10, pady=10)

# Add Headless Mode Checkbox
headless_var = BooleanVar()
ttk.Checkbutton(root, text="Run in Headless Mode", variable=headless_var).grid(row=3, column=0, columnspan=2, pady=10)

# Buttons
Button(root, text="Share Post", command=run_share).grid(row=4, column=0, columnspan=2, pady=10)
Button(root, text="Save Credentials", command=save_credentials).grid(row=5, column=0, padx=10, pady=10)
Button(root, text="Load Credentials", command=load_credentials).grid(row=5, column=1, padx=10, pady=10)

# Footer
Label(root, text="Powered by NEANG BUNTHANDY", font=("Arial", 10, "italic")).grid(row=6, column=0, columnspan=2, pady=10)

# Run the UI loop
root.mainloop()
