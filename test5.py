import tkinter as tk
from tkinter import messagebox
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

def automate_facebook():
    gmail = gmail_entry.get()
    password = password_entry.get()
    video_url = url_entry.get()

    if not gmail or not password:
        messagebox.showerror("Error", "Gmail and Password are required!")
        return

    if not video_url:
        messagebox.showerror("Error", "Video URL is required!")
        return

    # Set up Chrome options
    chrome_options = Options()
    chrome_options.add_experimental_option("detach", True)

    # Use WebDriverManager to auto-download the correct ChromeDriver
    service = Service(ChromeDriverManager().install())

    # Initialize the WebDriver
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        # Open Facebook and log in
        driver.get("https://www.facebook.com")
        email_field = driver.find_element(By.NAME, "email")
        email_field.send_keys(gmail)

        password_field = driver.find_element(By.NAME, "pass")
        password_field.send_keys(password)

        login_button = driver.find_element(By.NAME, "login")
        login_button.click()

        # Wait for login to complete
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "search"))
        )

        # Navigate to the video URL
        driver.get(video_url)

        # Verify the page has loaded by checking for the presence of the video
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "video"))
        )
        share_video(driver)

    except TimeoutException:
        messagebox.showerror("Error", "Could not load the video page. Please check the video URL.")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
    finally:
        driver.quit()

def share_video(driver):
    try:
        # Wait for the "Share" button to be clickable
        share_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Share')]"))
        )
        share_button.click()

        # Wait for the "Post" button in the share dialog and click it
        post_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Post')]"))
        )
        post_button.click()

        messagebox.showinfo("Success", "Video shared successfully!")
    except TimeoutException:
        messagebox.showerror("Error", "Could not locate Share/Post buttons. Check the video URL or your Facebook layout.")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred while sharing the video: {e}")

# Create GUI
root = tk.Tk()
root.title("Facebook Video Automation")

# Gmail input
gmail_label = tk.Label(root, text="Gmail:")
gmail_label.pack(pady=5)
gmail_entry = tk.Entry(root, width=30)
gmail_entry.pack(pady=5)

# Password input
password_label = tk.Label(root, text="Password:")
password_label.pack(pady=5)
password_entry = tk.Entry(root, width=30, show="*")
password_entry.pack(pady=5)

# Video URL input
url_label = tk.Label(root, text="Video URL:")
url_label.pack(pady=5)
url_entry = tk.Entry(root, width=30)
url_entry.pack(pady=5)

# Start automation button
start_button = tk.Button(root, text="Start Automation", command=automate_facebook)
start_button.pack(pady=20)

# Run the GUI loop
root.mainloop()