import os
import sys
import time
import pyautogui
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from tkinter import Tk, PhotoImage
from PIL import Image, ImageTk

# File to save and load account credentials
ACCOUNT_FILE = "accounts.txt"
LOG_FILE = "automation_log.txt"

def resource_path(relative_path):
    """Get the absolute path to the resource (handles PyInstaller)."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def log_message(message):
    """Log a message to the log file."""
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as log:
        log.write(f"[{timestamp}] {message}\n")
    print(message)

def save_account(email, password):
    """Save email and password to the account file."""
    try:
        with open(ACCOUNT_FILE, "a") as file:
            file.write(f"{email},{password}\n")
        log_message("Account information saved successfully.")
    except Exception as e:
        log_message(f"Error saving account: {str(e)}")

def load_account():
    """Load email-password pairs from the account file."""
    accounts = []
    if os.path.exists(ACCOUNT_FILE):
        try:
            with open(ACCOUNT_FILE, "r") as file:
                for line in file:
                    parts = line.strip().split(",")
                    if len(parts) == 2:
                        accounts.append((parts[0], parts[1]))
            log_message(f"Loaded {len(accounts)} accounts from file.")
        except Exception as e:
            log_message(f"Error loading account file: {str(e)}")
    else:
        log_message("No account file found.")
    return accounts

def size_chrome(width=400, height=800):
    """Set up Chrome browser with specific size and settings."""
    try:
        options = webdriver.ChromeOptions()
        options.add_experimental_option("detach", True)
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        prefs = {
            "profile.default_content_setting_values.notifications": 2,
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False
        }
        options.add_experimental_option("prefs", prefs)

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.set_window_size(width, height)
        log_message(f"Chrome window size set to {width}x{height}.")
        return driver
    except WebDriverException as e:
        log_message(f"WebDriver error while setting up Chrome: {str(e)}")
        return None
    except Exception as e:
        log_message(f"Error while setting up Chrome: {str(e)}")
        return None

def open_facebook(driver):
    """Open Facebook homepage."""
    try:
        driver.get("https://www.facebook.com/")
        log_message("Opened Facebook homepage.")
    except WebDriverException as e:
        log_message(f"WebDriver error while opening Facebook: {str(e)}")
    except Exception as e:
        log_message(f"Error while opening Facebook: {str(e)}")

def login_facebook(driver, email, password):
    """Log in to Facebook using the provided email and password."""
    try:
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "email"))
        ).send_keys(email)
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "pass"))
        ).send_keys(password)
        WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.NAME, "login"))
        ).click()
        WebDriverWait(driver, 30).until(
            EC.url_contains("facebook.com")
        )
        log_message(f"Logged in successfully with {email}.")

        handle_two_factor_auth(driver)

    except TimeoutException:
        log_message(f"Login timed out for {email}.")
    except NoSuchElementException as e:
        log_message(f"Element not found during login for {email}: {e}")
    except Exception as e:
        log_message(f"Error logging in for {email}: {e}")

def handle_two_factor_auth(driver):
    """Handle Facebook's two-factor authentication if prompted."""
    try:
        tfa_code_input = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "approvals_code"))
        )
        tfa_code = input("Enter the 2FA code sent to your device: ")
        tfa_code_input.send_keys(tfa_code)
        WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.ID, "checkpointSubmitButton"))
        ).click()
        log_message("Two-factor authentication completed.")
    except TimeoutException:
        log_message("Two-factor authentication timed out.")
    except Exception as e:
        log_message(f"Error during two-factor authentication: {e}")

def watch_video(driver, video_url):
    """Navigate to a specific Facebook video URL."""
    try:
        driver.get(video_url)
        log_message(f"Navigated to video URL: {video_url}")
        time.sleep(5)
        log_message("Video loaded.")
    except WebDriverException as e:
        log_message(f"WebDriver error while navigating to video: {str(e)}")
    except Exception as e:
        log_message(f"Error while navigating to video: {str(e)}")

def share_video(driver):
    """Click the Share button on the video."""
    xpaths = [
        '/html/body/div[1]/div/div[1]/div/div[3]/div/div/div[1]/div[1]/div[2]/div/div[2]/div[1]/div[3]/div/div/div/div/div[1]/div/div[4]/div[1]/div[2]/span',  # Share button on video page
        '//*[text()="Share"]',  # Standard Share button
        '//button[contains(@class, "share")]'  # Fallback class-based XPath
        '//div[@aria-label="Share"]',
        '//span[text()="Share"]'
    ]
    try:
        for xpath in xpaths:
            try:
                share_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
                share_button.click()
                log_message(f"Clicked the Share button using XPath: {xpath}")
                return
            except TimeoutException:
                continue  # Try the next XPath

        log_message("All attempts to find the Share button failed.")
    except Exception as e:
        log_message(f"Unexpected error while sharing the video: {str(e)}")

def click_button_using_image(image_path):
    """Locate and click a button using an image."""
    try:
        if not os.path.exists(image_path):
            log_message(f"Image file not found: {image_path}. Please check the file path.")
            return

        time.sleep(2)
        button_location = pyautogui.locateOnScreen(image_path, confidence=0.9)
        if button_location:
            button_center = pyautogui.center(button_location)
            pyautogui.moveTo(button_center)
            pyautogui.click()
            log_message(f"Clicked button using image at {button_center}.")
        else:
            log_message(f"Button not found using image: {image_path}. Please ensure the image matches the button on screen.")
    except Exception as e:
        log_message(f"Error during image click operation for {image_path}: {str(e)}")

def start_automation():
    """Automate tasks for multiple accounts."""
    accounts = load_account()
    video_url = url_entry.get()

    if not video_url:
        messagebox.showwarning("Input Error", "Please provide a video URL.")
        log_message("Automation aborted: No video URL provided.")
        return

    batch_size = 5
    for i in range(0, len(accounts), batch_size):
        batch = accounts[i:i + batch_size]
        log_message(f"Processing batch {i // batch_size + 1}...")

        for email, password in batch:
            driver = size_chrome()
            if driver:
                try:
                    open_facebook(driver)
                    login_facebook(driver, email, password)
                    watch_video(driver, video_url)
                    share_video(driver)

                    for img in ["button_share1.png", "button_share2.png"]:
                        click_button_using_image(img)

                    time.sleep(6)  # Wait before closing to ensure smooth transitions

                except Exception as e:
                    log_message(f"Error processing account {email}: {str(e)}")
                finally:
                    log_message(f"Closing browser for account {email}.")
                    driver.quit()

def paste_url():
    """Paste URL from clipboard."""
    try:
        clipboard_url = root.clipboard_get()
        url_entry.delete(0, tk.END)
        url_entry.insert(0, clipboard_url)
        log_message("Pasted URL from clipboard.")
    except Exception as e:
        log_message(f"Error pasting URL: {str(e)}")

def save_current_credentials():
    """Save credentials from input fields."""
    email = email_entry.get()
    password = password_entry.get()
    if email and password:
        save_account(email, password)
        log_message("Credentials saved.")
        messagebox.showinfo("Success", "Credentials saved successfully.")
    else:
        messagebox.showwarning("Warning", "Please enter valid email and password to save.")

def load_saved_credentials():
    """Load saved credentials into input fields."""
    accounts = load_account()
    if accounts:
        email, password = accounts[0]
        email_entry.delete(0, tk.END)
        email_entry.insert(0, email)
        password_entry.delete(0, tk.END)
        password_entry.insert(0, password)
        log_message("Loaded saved credentials.")
        messagebox.showinfo("Success", "Loaded saved credentials.")
    else:
        log_message("No saved credentials found.")
        messagebox.showwarning("Warning", "No saved credentials found.")

# GUI Setup
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Facebook Automation")
root.geometry("500x500")

title_label = ctk.CTkLabel(root, text="Facebook Automation", font=("Arial", 20, "bold"))
title_label.pack(pady=20)

input_frame = ctk.CTkFrame(root, corner_radius=10)
input_frame.pack(pady=20, padx=20, fill="both", expand=True)

email_label = ctk.CTkLabel(input_frame, text="Email:", font=("Arial", 14))
email_label.pack(pady=(10, 5), anchor="w", padx=10)
email_entry = ctk.CTkEntry(input_frame, width=400)
email_entry.pack(pady=5, padx=10)

password_label = ctk.CTkLabel(input_frame, text="Password:", font=("Arial", 14))
password_label.pack(pady=(10, 5), anchor="w", padx=10)
password_entry = ctk.CTkEntry(input_frame, width=400, show="*")
password_entry.pack(pady=5, padx=10)

url_label = ctk.CTkLabel(input_frame, text="Video URL:", font=("Arial", 14))
url_label.pack(pady=(10, 5), anchor="w", padx=10)
url_entry = ctk.CTkEntry(input_frame, width=400)
url_entry.pack(pady=5, padx=10)

button_frame = ctk.CTkFrame(root, corner_radius=10)
button_frame.pack(pady=20)

load_button = ctk.CTkButton(button_frame, text="Load Credentials", command=load_saved_credentials, width=150)
load_button.grid(row=0, column=0, padx=10, pady=10)

save_button = ctk.CTkButton(button_frame, text="Save Credentials", command=save_current_credentials, width=150)
save_button.grid(row=0, column=1, padx=10, pady=10)

paste_button = ctk.CTkButton(button_frame, text="Paste Link", command=paste_url, width=150)
paste_button.grid(row=1, column=0, padx=10, pady=10)

start_button = ctk.CTkButton(button_frame, text="Start Automation", command=start_automation, width=150)
start_button.grid(row=1, column=1, padx=10, pady=10)

footer_label = ctk.CTkLabel(root, text="Developed by Phath", font=("Arial", 10, "italic"))
footer_label.pack(pady=10)

root.mainloop()
