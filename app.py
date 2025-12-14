from flask import Flask, request, jsonify, render_template
from main import processCommand, speak
import musicLibrary

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/command", methods=["POST"])
def command():
    data = request.json
    user_command = data.get("command", "")

    # --- Music commands ---
    if user_command.lower().startswith("play"):
        song_name = user_command.replace("play", "").strip().lower()
        for key in musicLibrary.music:
            if key.lower() == song_name:
                link = musicLibrary.music[key]
                speak(f"Playing {key}")  # Server-side speech
                return jsonify({"response": f"Playing {key}", "music_link": link})
        return jsonify({"response": f"Could not find {song_name} in your music library."})

    # --- Other commands ---
    processCommand(user_command)
    return jsonify({"response": f"Command executed: {user_command}"})

if __name__ == "__main__":
    app.run(debug=True)
