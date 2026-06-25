import sys
sys.stdout.reconfigure(encoding='utf-8')
from agents.youtube_agent import YouTubeAgent
from agents.application_agent import ApplicationAgent
import sqlite3


def get_one_pending_job():
    conn = sqlite3.connect("data/applications.db")
    cursor = conn.cursor()
    
    # Grab the oldest unvisited job link
    cursor.execute("SELECT id, job_url, video_title FROM job_links WHERE status = 'pending' LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    return row

def update_job_status(job_id, new_status):
    conn = sqlite3.connect("data/applications.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE job_links SET status = ? WHERE id = ?", (new_status, job_id))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    print("--- Phase 1: Refreshing Job Links via YouTube ---")
    yt_agent = YouTubeAgent()
    yt_agent.run()
    
    print("--- Phase 2: Processing Next Application ---")
    pending_job = get_one_pending_job()
    
    if not pending_job:
        print("All caught up! No pending job application links found in your database.")
    else:
        job_id, job_url, video_title = pending_job
        print(f"Next up: {job_url} \n(Found in video: {video_title})")
        
        # Run the browser controller on this specific link
        app_agent = ApplicationAgent()
        app_agent.process_application(job_url)
        
        # After the browser closes, update its status so we don't pick it up next time
        update_job_status(job_id, "reviewed")
        print(f"Job link updated to 'reviewed'.")