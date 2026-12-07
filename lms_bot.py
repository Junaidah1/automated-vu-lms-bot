import os
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ===========================
# 1. SETUP CREDENTIALS
# ===========================
VU_ID = os.environ["VU_ID"]
VU_PASSWORD = os.environ["VU_PASSWORD"]

# ===========================
# 2. EMAIL FUNCTION
# ===========================
def send_email_report(report_text):
    sender_email = os.environ.get("GMAIL_EMAIL")
    app_password = os.environ.get("GMAIL_APP_PASSWORD")
    receiver_email = sender_email

    if not sender_email or not app_password:
        print("❌ GMAIL_EMAIL ya GMAIL_APP_PASSWORD secret set nahi hai")
        return

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = "VU LMS Daily Report"
    msg.attach(MIMEText(report_text, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(msg)
        server.quit()
        print("✅ Email sent successfully!")
    except Exception as e:
        print(f"❌ Email failed: {e}")

# ===========================
# 3. MAIN LOGIC
# ===========================
def check_lms():
    print("🚀 Starting LMS Checker...")

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        # A. LOGIN
        print("🔑 Logging in...")
        driver.get("https://vulms.vu.edu.pk/")

        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "txtStudentID"))).send_keys(VU_ID)
        driver.find_element(By.ID, "txtPassword").send_keys(VU_PASSWORD)
        driver.find_element(By.ID, "ibtnLogin").click()

        WebDriverWait(driver, 20).until(EC.url_contains("Home.aspx"))
        print("✅ Logged in.")

        # B. POPUP KILLER
        time.sleep(3)
        try:
            webdriver.ActionChains(driver).send_keys("\ue00c").perform()
        except:
            pass

        # C. NAVIGATE TO CLASSIC VIEW
        print("📅 Navigating to Classic View...")
        try:
            driver.execute_script("document.getElementById('lbtnActivityCalendar').click();")
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "tabHClassic")))
            driver.execute_script("document.getElementById('tabHClassic').click();")
            print("✅ Switched to Classic Tab.")
        except Exception as e:
            print(f"⚠️ Navigation Warning: {e}")

        time.sleep(5)

        # D. CHECK SECTIONS
        print("🔍 Scanning To-Do List...")
        alerts = []

        def check_section(div_id, label, ignore_phrase):
            try:
                div = driver.find_element(By.ID, div_id)
                text = div.text.strip()
                print(f"[{label}] Found Text: {text[:30]}...")
                if text and ignore_phrase not in text:
                    return f"• {label} Pending"
            except:
                pass
            return None

        if res := check_section("divToDoAssignmentsGV", "📝 Assignments", "No Assignment is pending"):
            alerts.append(res)
        if res := check_section("divToDoQuizzesGV", "🧠 Quizzes", "No Quiz is pending"):
            alerts.append(res)
        if res := check_section("divToDoGDBGV", "🗣️ GDBs", "No GDB is pending"):
            alerts.append(res)

        # E. SEND REPORT
        if alerts:
            msg = "⚠️ VU LMS Alert:\n\n" + "\n".join(alerts)
        else:
            msg = "✅ No Pending Work! (Verified via Classic View)"

        print(f"Report: {msg}")
        send_email_report(msg)

    except Exception as e:
        print(f"❌ Critical Error: {e}")
        print(f"Stuck at: {driver.current_url}")
        send_email_report(f"❌ VU Bot Error:\n\n{e}")

    finally:
        driver.quit()

if __name__ == "__main__":
    check_lms()
