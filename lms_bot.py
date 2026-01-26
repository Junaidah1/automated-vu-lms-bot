import os
import time
import requests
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
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    try:
        requests.post(url, json=payload)
        print("✅ Telegram message sent!")
    except Exception as e:
        print(f"❌ Failed to send Telegram: {e}")

# ===========================
# 2. MAIN LOGIC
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
        
        # Enter ID
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "txtStudentID"))).send_keys(VU_ID)
        
        # Enter Password
        driver.find_element(By.ID, "txtPassword").send_keys(VU_PASSWORD)
        
        # Click Login (UPDATED ID HERE)
        driver.find_element(By.ID, "ibtnLogin").click()

        # Wait for Home Page
        WebDriverWait(driver, 20).until(EC.url_contains("Home.aspx"))
        print("✅ Logged in.")

        # B. POPUP KILLER (Close Important Announcements)
        time.sleep(3)
        try:
            webdriver.ActionChains(driver).send_keys("\ue00c").perform() # ESC key
        except:
            pass

        # C. NAVIGATE TO CLASSIC VIEW
        print("📅 Navigating to Classic View...")
        try:
            # Force click Activity Calendar
            driver.execute_script("document.getElementById('lbtnActivityCalendar').click();")
            
            # Wait for Classic Tab and Force Click it
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "tabHClassic")))
            driver.execute_script("document.getElementById('tabHClassic').click();")
            
            print("✅ Switched to Classic Tab.")
        except Exception as e:
            print(f"⚠️ Navigation Warning: {e}")

        time.sleep(5) 

        # D. CHECK SECTIONS (Exact Phrase Matching)
        print("🔍 Scanning To-Do List...")
        alerts = []

        def check_section(div_id, label, ignore_phrase):
            try:
                # Find the box
                div = driver.find_element(By.ID, div_id)
                text = div.text.strip()
                
                # Debug: Print what the bot sees
                print(f"[{label}] Found Text: {text[:30]}...") 

                # Logic: If text exists AND it does NOT contain the "No...pending" phrase
                if text and ignore_phrase not in text:
                    return f"• {label} Pending"
            except:
                pass
            return None

        # Check Assignments 
        if res := check_section("divToDoAssignmentsGV", "📝 Assignments", "No Assignment is pending"): alerts.append(res)
        
        # Check Quizzes 
        if res := check_section("divToDoQuizzesGV", "🧠 Quizzes", "No Quiz is pending"): alerts.append(res)
        
        # Check GDBs
        if res := check_section("divToDoGDBGV", "🗣️ GDBs", "No GDB is pending"): alerts.append(res)

        # E. SEND REPORT
        if alerts:
            msg = "⚠️ *VU LMS Alert:*\n\n" + "\n".join(alerts)
        else:
            msg = "✅ No Pending Work! (Verified via Classic View)"

        print(f"Report: {msg}")
        send_telegram(msg)

    except Exception as e:
        print(f"❌ Critical Error: {e}")
        print(f"Stuck at: {driver.current_url}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    check_lms()