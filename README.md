# 🎓 VU LMS Automation Bot

![Python](https://img.shields.io/badge/Python-3.9-blue?style=for-the-badge&logo=python&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-4.0-green?style=for-the-badge&logo=selenium&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)

A serverless Python automation bot that checks the Virtual University (VU) LMS for pending **Assignments**, **Quizzes**, and **GDBs**, and sends a daily report to your **Telegram**.

Gone are the days of logging in manually just to see "No Assignment Pending." 

## 🌟 Features

* **Zero-Touch Automation:** Runs automatically every morning at 8:00 AM using **GitHub Actions Cron**.
* **Smart Navigation:** Uses Selenium WebDriver to:
    * Handle secure login (Authentication).
    * Bypass "Important Announcement" popups.
    * Navigate to the "Classic View" for accurate data scraping.
* **Reliable Alerts:** Sends a Telegram notification **only** if homework is found (or a confirmation message if clear).
* **Secure:** Credentials are managed via GitHub Secrets (Encryption), ensuring your password is never exposed in the code.
* **Cost:** $0.00 (Running on GitHub Free Tier).

## 🛠️ Tech Stack

* **Language:** Python 3.x
* **Browser Automation:** Selenium WebDriver (Headless Chrome)
* **Cloud Infrastructure:** GitHub Actions (Ubuntu Runners)
* **Notifications:** Telegram Bot API
* **Dependency Management:** `pip` & `requirements.txt`

## ⚙️ How It Works
```mermaid
graph LR
    A[GitHub Actions Cron] -->|Trigger 8:00 AM| B(Ubuntu Server)
    B --> C{Selenium Bot}
    C -->|Login & Scrape| D[VU LMS]
    D -->|Return Data| C
    C -->|If Pending Work| E[Telegram Alert]
```

1.  **Trigger:** GitHub Actions wakes up the bot on a schedule (defined in `.yml`).
2.  **Environment:** It spins up a temporary Ubuntu server and installs Chrome/Python.
3.  **Execution:**
    * The script retrieves encrypted credentials from GitHub Secrets.
    * It logs into `vulms.vu.edu.pk`.
    * It parses the specific HTML tables in the 'Activity Calendar'.
4.  **Notification:** It pushes the results to your Telegram Chat and terminates the server.

## 🚀 Setup Guide (Run this yourself)

Want to use this for your own LMS? Follow these steps:

### 1. Fork this Repository
Click the **Fork** button at the top right of this page to copy the code to your own GitHub account.

### 2. Get Your Credentials
You need 4 pieces of information:
* **VU_ID**: Your student ID (e.g., `BC123456789`).
* **VU_PASSWORD**: Your LMS password.
* **TELEGRAM_TOKEN**: Create a bot via [@BotFather](https://t.me/botfather) on Telegram.
* **CHAT_ID**: Get your personal ID via [@userinfobot](https://t.me/userinfobot).

### 3. Add Secrets to GitHub
Go to your forked repository:
1.  Click **Settings** > **Secrets and variables** > **Actions**.
2.  Click **New repository secret**.
3.  Add the 4 secrets listed above exactly as named.

### 4. Activate the Bot
1.  Go to the **Actions** tab.
2.  Click **I understand my workflows, go ahead and enable them**.
3.  Select **Daily VU LMS Check** on the left.
4.  Click **Run workflow** to test it immediately!

## 📂 Project Structure

```text
├── .github/workflows/
│   └── daily_check.yml   # The Cron Schedule (8:00 AM)
├── lms_bot.py            # Main Python Script
├── requirements.txt      # Python Dependencies
└── README.md             # Documentation
```
⚠️ Disclaimer: This project is a personal productivity tool designed for educational purposes. It automates the login process for the user's own account to check for pending tasks.

Rate Limiting: This tool is configured to run only once per day to ensure zero impact on university servers.

Responsibility: The developer is not responsible for any misuse of this code. Users are advised to use this responsibly and in compliance with their university's IT policies.
