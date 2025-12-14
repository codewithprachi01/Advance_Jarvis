import speech_recognition as sr
import webbrowser
import musicLibrary
import requests
from google import genai
from gtts import gTTS
import pygame
import os
import datetime
import wikipedia

# ------------------ CONFIG ------------------
client = genai.Client(api_key="AIzaSyDWneQtqZvU-6591DOGbR6R1X6otazX2H4")  # Replace with your Gemini API key
newsapi = "YOUR_NEWSAPI_KEY"  # Replace with your NewsAPI key

recognizer = sr.Recognizer()
last_command = None

# ------------------ SPEAK FUNCTION ------------------
def speak(text):
    try:
        tts = gTTS(text)
        filename = "temp.mp3"
        tts.save(filename)

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        # Wait until speech is done
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

        if os.path.exists(filename):
            os.remove(filename)

    except Exception as e:
        print("Error in speak():", e)

# ------------------ AI PROCESS FUNCTION ------------------
def aiProcess(command):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"You are Jarvis, a helpful assistant. User said: {command}. Reply shortly and clearly."
        )
        return response.text
    except Exception as e:
        return f"Sorry, I couldn't process that. Error: {e}"

# ------------------ COMMAND HANDLER ------------------
def processCommand(c):
    global last_command
    c = c.lower()
    last_command = c

    # --- Write code to file (Simplified & Auto Filename) ---
    if "write a program" in c or "create a python file" in c:
        try:
            words = c.split()
            filename = "program.py"  # default name
            if len(words) > 3:  
                # take last word as filename if meaningful
                last_word = words[-1]
                if last_word.isalpha():
                    filename = last_word + ".py"

            # Generate code using AI
            program_request = c.replace("write a program", "").replace("create a python file", "").strip()
            if not program_request:
                program_request = "a simple Python program"

            code_response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"Write a Python program: {program_request}"
            )

            # Save code
            with open(filename, "w", encoding="utf-8") as f:
                f.write(code_response.text)

            speak(f"Program written to {filename}")

        except Exception as e:
            speak(f"Sorry, I could not write the program. Error: {e}")
        return

    # Websites
    websites = {
        "google": "https://google.com",
        "facebook": "https://facebook.com",
        "youtube": "https://youtube.com",
        "linkedin": "https://linkedin.com",
        "instagram": "https://instagram.com",
        "whatsapp": "https://web.whatsapp.com"
    }
    for site, url in websites.items():
        if f"open {site}" in c:
            webbrowser.open(url)
            speak(f"Opening {site}")
            return

    # Date & Time
    if "time" in c:
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {now}")
        return
    if "date" in c:
        today = datetime.datetime.now().strftime("%A, %d %B %Y")
        speak(f"Today's date is {today}")
        return

    # Music
    if c.startswith("play"):
        song_name = c.replace("play", "").strip()
        if song_name in musicLibrary.music:
            link = musicLibrary.music[song_name]
            speak(f"Playing {song_name}")
            webbrowser.open(link)
        else:
            speak(f"Could not find {song_name} in your music library.")
        return

    # News
    if "news" in c:
        try:
            r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
            if r.status_code == 200:
                articles = r.json().get('articles', [])
                for article in articles[:5]:
                    speak(article['title'])
            else:
                speak("Couldn't fetch news.")
        except Exception:
            speak("Error fetching news.")
        return

    # Wikipedia
    if "wikipedia" in c:
        query = c.replace("wikipedia", "").strip()
        if query:
            summary = wikipedia.summary(query, sentences=2)
            speak(summary)
        else:
            speak("Say a topic to search on Wikipedia.")
        return

    # Repeat last command
    if "again" in c or "repeat" in c:
        if last_command:
            speak("Repeating last command")
            processCommand(last_command)
        else:
            speak("No previous command to repeat")
        return

    # Exit
    if "exit" in c or "goodbye" in c:
        speak("Shutting down, goodbye!")
        exit()

    # Fallback to AI
    output = aiProcess(c)
    speak(output)

# ------------------ MAIN ------------------
if __name__ == "__main__":
    speak("Initializing Jarvis...")
    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Listening...")
                audio = recognizer.listen(source, timeout=4, phrase_time_limit=2)
            word = recognizer.recognize_google(audio)
            print("Heard:", word)

            if "jarvis" in word.lower():
                speak("Yes?")
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = recognizer.listen(source)
                    command = recognizer.recognize_google(audio)
                    print("Command:", command)
                    processCommand(command)
        except Exception as e:
            print("Error:", e)
