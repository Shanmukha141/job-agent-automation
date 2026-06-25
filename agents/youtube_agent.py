import feedparser
import re
import sqlite3
import json

class YouTubeAgent:
    def __init__(self):
        self.db_path = "data/applications.db"
        self.url_pattern = re.compile(r'https?://\S+')

    def get_channels(self):
        with open("config/channels.json", "r") as f:
            data = json.load(f)
        return data.get("channels", [])

    def is_valid_job_link(self, url):
        """Checks if a URL is a valid job link by blocking junk domains."""
        url_lower = url.lower()
        blocked_domains = [
            "youtube.com", "youtu.be", "t.me", "telegram.me", 
            "instagram.com", "facebook.com", "fb.com", "fb.me", 
            "twitter.com", "x.com", "discord.com", "discord.gg",
            "topmate.io", "razorpay.com", "udemy.com", 
            "drive.google.com", "linktr.ee", "wa.me"
        ]
        
        if any(domain in url_lower for domain in blocked_domains):
            return False
        return True

    def is_2026_eligible(self, title, description):
        """Checks if the video is applicable for 2026 graduates."""
        text = f"{title} {description}"
        
        # Regex to find any 4-digit year in the 202x range (2020-2029)
        years_mentioned = re.findall(r'202\d', text)
        
        # If no specific batch years are mentioned, assume it's open to anyone
        if not years_mentioned:
            return True
            
        # If years ARE mentioned, '2026' must be one of them
        if '2026' in years_mentioned:
            return True
            
        # Years were found, but 2026 was not among them
        return False

    def extract_links_from_channel(self, channel_id):
        print(f"Scanning channel: {channel_id}...")
        rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        feed = feedparser.parse(rss_url)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        new_links_found = 0

        for entry in feed.entries[:3]:
            video_title = entry.title
            video_url = entry.link
            description = entry.get('summary', entry.get('media_description', ''))
            
            # --- THE NEW BATCH FILTER ---
            if not self.is_2026_eligible(video_title, description):
                print(f"-> Skipping video: '{video_title}' (Not for 2026 batch)")
                continue
            
            urls = self.url_pattern.findall(description)
            
            for url in urls:
                if not self.is_valid_job_link(url):
                    continue
                    
                try:
                    cursor.execute("""
                        INSERT INTO job_links (channel_id, video_title, video_url, job_url)
                        VALUES (?, ?, ?, ?)
                    """, (channel_id, video_title, video_url, url))
                    new_links_found += 1
                except sqlite3.IntegrityError:
                    pass

        conn.commit()
        conn.close()
        print(f"Found {new_links_found} actual job links for this channel.\n")

    def run(self):
        channels = self.get_channels()
        for channel in channels:
            self.extract_links_from_channel(channel)