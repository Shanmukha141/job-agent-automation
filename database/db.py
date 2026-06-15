import sqlite3
import os

def setup_database():
    # Ensure the data folder exists
    os.makedirs("data", exist_ok=True)
    
    conn = sqlite3.connect("data/applications.db")
    cursor = conn.cursor()

    # Create a table to store extracted job links
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        channel_id TEXT,
        video_title TEXT,
        video_url TEXT,
        job_url TEXT UNIQUE,
        status TEXT DEFAULT 'pending'
    )
    """)

    conn.commit()
    conn.close()
    print("Database setup complete. Table 'job_links' is ready.")

def export_job_links_to_file(filename="job_links.txt"):
    conn = sqlite3.connect("data/applications.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT job_url FROM job_links")
    links = cursor.fetchall()
    
    with open(filename, "w", encoding="utf-8") as f:
        for link in links:
            f.write(link[0] + "\n")
            
    conn.close()
    print(f"Exported {len(links)} job links to {filename}")

if __name__ == "__main__":
    setup_database()