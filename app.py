import os
import json
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Configure Gemini
# In production, use os.environ.get("GEMINI_API_KEY")
API_KEY = "AIzaSyDp9lerW_Y7rE9hA2NIensZVGd5ANglE7g"
genai.configure(api_key=API_KEY)

# Use the user-requested model name
MODEL_NAME = "gemini-flash-latest"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.json
        title = data.get("title", "")
        content = data.get("content", "")

        if not title or not content:
            return jsonify({"error": "Title and content are required"}), 400

        # Construct the prompt
        prompt = f"""
        You are an expert YouTube scriptwriter and visual director.
        
        Task:
        1. Analyze the following Input Title and Content.
        2. Create a comprehensive, engaging speech/script based on this content. 
           - The speech must be approximately 8 minutes long when read aloud (aim for roughly 1200 words).
           - The tone should be modern, professional, and captivating.
           - CRITICAL: You must include a warm, engaging OPENING (Welcome to the channel) and a strong CLOSING (Thank you, reminder to subscribe and hit the notification bell).
        3. Break this script down into a HIGH FREQUENCY of "Scenes". 
           - To keep the video visually dynamic, each scene should only cover 2-3 sentences of audio (approx 10-15 seconds). 
           - Do not create long blocks of text for a single scene.
        4. For each Scene, provide:
           - "text": The exact segment of the script to be read.
           - "prompt": A highly detailed, artistic AI image generation prompt (Midjourney/style) describing the visuals for this specific segment. 
             The visual style should be "beautiful, modern, cinematic, 8k resolution, hyper-realistic".

        Input Title: {title}
        Input Content: {content}

        Output Format:
        Return ONLY valid JSON with this structure:
        {{
            "summary_text": "A very brief 1-paragraph intro describing the angle taken.",
            "scenes": [
                {{
                    "text": "Script segment text (max 2-3 sentences)...",
                    "prompt": "Visual description..."
                }},
                ...
            ]
        }}
        """

        model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            generation_config={"response_mime_type": "application/json"},
        )

        response = model.generate_content(prompt)

        # Parse the response
        try:
            result_json = json.loads(response.text)
            return jsonify(result_json)
        except json.JSONDecodeError:
            # Fallback if model didn't return perfect JSON (rare with response_mime_type, but possible)
            return jsonify({"error": "Failed to parse model output"}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
