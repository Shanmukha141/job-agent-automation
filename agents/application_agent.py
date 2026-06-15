import json
import os
import google.generativeai as genai
from browser.browser_controller import BrowserController

class ApplicationAgent:
    def __init__(self):
        self.browser_ctrl = BrowserController()
        self.profile = self.load_json("config/profile.json")
        self.settings = self.load_json("config/settings.json")
        self.resume_path = os.path.abspath("resume/resume.pdf")
        
        # Initialize the AI Brain
        api_key = self.settings.get("gemini_api_key", "")
        if api_key:
            genai.configure(api_key=api_key)
            self.ai_model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            self.ai_model = None
            print("WARNING: No Gemini API Key found in settings.json!")

    def load_json(self, filepath):
        try:
            with open(filepath, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Could not find {filepath}")
            return {}

    def generate_ai_answer(self, question):
        """Asks Gemini to write an answer based on your profile."""
        if not self.ai_model:
            return "AI disabled. Please fill manually."
            
        prompt = f"""
        You are applying for a job. Here is your profile information:
        {json.dumps(self.profile, indent=2)}
        
        The application asks this question: "{question}"
        
        Write a brief, highly professional 1-2 sentence answer. Do not use placeholders. 
        Answer from the first-person perspective ('I').
        """
        
        try:
            response = self.ai_model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"AI Error: {e}")
            return "Error generating answer."

    def auto_fill_form(self, page):
        print("Analyzing page elements to locate form fields...")
        
        # 1. Fill Text Inputs
        field_mappings = {
            "first_name": ["first_name", "firstname", "first name"],
            "last_name": ["last_name", "lastname", "last name"],
            "email": ["email", "e-mail"],
            "phone": ["phone", "mobile", "tel"],
            "linkedin": ["linkedin"],
            "github": ["github"]
        }

        inputs = page.query_selector_all("input:not([type='hidden']):not([type='submit'])")
        
        for input_element in inputs:
            # Check for file uploads (MODULE 4: RESUME UPLOAD)
            if input_element.get_attribute("type") == "file":
                try:
                    if os.path.exists(self.resume_path):
                        input_element.set_input_files(self.resume_path)
                        print("-> Uploaded Resume successfully!")
                except Exception as e:
                    print("-> Could not automatically upload resume.")
                continue

            # Fill standard profile fields
            combined_hints = f"{input_element.get_attribute('id')} {input_element.get_attribute('name')} {input_element.get_attribute('placeholder')}".lower()
            
            for profile_key, keywords in field_mappings.items():
                if any(keyword in combined_hints for keyword in keywords):
                    try:
                        input_element.fill(self.profile.get(profile_key, ""))
                        print(f"-> Filled [{profile_key}]")
                        break
                    except Exception:
                        pass

        # 2. Answer Custom Questions with AI (MODULE 3)
        textareas = page.query_selector_all("textarea")
        for box in textareas:
            question_hint = (box.get_attribute("name") or box.get_attribute("aria-label") or "Why should we hire you?").lower()
            print(f"Found a text question: {question_hint}")
            
            ai_answer = self.generate_ai_answer(question_hint)
            print(f"-> AI drafted answer: {ai_answer}")
            try:
                box.fill(ai_answer)
            except Exception:
                pass

    def process_application(self, job_url):
        print(f"\nOpening browser for: {job_url}")
        page = self.browser_ctrl.start()
        
        try:
            page.goto(job_url, timeout=60000)
            page.wait_for_timeout(3000)
            
            self.auto_fill_form(page)
            
            print("\n=======================================================")
            print("ASSISTANT PAUSED: Review the AI's answers and the resume upload.")
            print("Press ENTER in this terminal to close the browser.")
            print("=======================================================")
            input()
            
        except Exception as e:
            print(f"Error handling link: {e}")
        finally:
            self.browser_ctrl.stop()