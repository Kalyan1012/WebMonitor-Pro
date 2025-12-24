import requests
import sqlite3
from datetime import datetime
import concurrent.futures

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect("monitor_results.db")
    cursor = conn.cursor()
    # Create a table to store our results
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS uptime_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT,
            status TEXT,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

# --- THE WORKER FUNCTION ---
def check_site(url):
    url = url.strip()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        response = requests.get(url, timeout=5)
        status = "UP" if response.status_code == 200 else f"DOWN ({response.status_code})"
    except Exception:
        status = "ERROR"
    
    # Return a tuple of data to be saved in SQL
    return (url, status, timestamp)

def main():
    init_db() # Create the DB if it doesn't exist
    
    with open("websites.txt", "r") as file:
        urls = file.readlines()

    print(f"--- Level 3: Checking {len(urls)} sites with SQL Logging ---")

    # Use Threading from Level 2
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(check_site, urls))

    # --- SAVE TO SQL ---
    conn = sqlite3.connect("monitor_results.db")
    cursor = conn.cursor()
    # Insert all results into the database at once
    cursor.executemany("INSERT INTO uptime_logs (url, status, timestamp) VALUES (?, ?, ?)", results)
    conn.commit()
    conn.close()

    print("--- Done! Data saved to monitor_results.db ---")

if __name__ == "__main__":
    main()