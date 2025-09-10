import os
import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

# Path to local SQLite database
DB_PATH = "nyu_events.db"

# ----------- Step 1: Scrape NYU Tandon Events -----------
def scrape_nyu_tandon_events():
    url = "https://engineering.nyu.edu/events"
    resp = requests.get(url)
    soup = BeautifulSoup(resp.content, "html.parser")

    events = []
    # Adjust selectors based on actual page structure
    for ev in soup.select("div.events-listing div.event-item"):
        title_el = ev.select_one("h3")
        date_el = ev.select_one("time")
        if title_el and date_el:
            events.append((title_el.get_text(strip=True), date_el.get_text(strip=True)))
    return events

# ----------- Step 2: Save Events to SQLite -----------
def save_events(events):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            date TEXT NOT NULL,
            fetched_at TEXT NOT NULL
        )
    """)
    for title, date in events:
        cur.execute(
            "INSERT INTO events (title, date, fetched_at) VALUES (?, ?, ?)",
            (title, date, datetime.now().isoformat())
        )
    conn.commit()
    conn.close()

# ----------- Step 3: Send Email Digest via SendGrid -----------
def send_digest(events):
    to_email = os.getenv("TO_EMAIL")
    from_email = os.getenv("FROM_EMAIL")

    if not to_email or not from_email:
        print("Missing TO_EMAIL or FROM_EMAIL environment variables.")
        return

    body = "Here are the latest NYU Tandon events:\n\n"
    for title, date in events:
        body += f"- {title} — {date}\n"

    message = Mail(
        from_email=from_email,
        to_emails=to_email,
        subject="NYU Tandon Events Digest",
        plain_text_content=body
    )

    try:
        sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
        sg.send(message)
        print(f"Email sent to {to_email}")
    except Exception as e:
        print(f"Error sending email: {e}")

# ----------- Main Script -----------
if __name__ == "__main__":
    events = scrape_nyu_tandon_events()
    if events:
        save_events(events)
        send_digest(events)
        print(f"Saved and emailed {len(events)} events.")
    else:
        print("No events found.")
