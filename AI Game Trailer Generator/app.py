from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv
import google.generativeai as genai
from gtts import gTTS
from moviepy.editor import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import tempfile
import uuid
import time

# Load environment variables
load_dotenv()

# Configure Google Generative AI
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
else:
    print("Warning: GOOGLE_API_KEY not found in environment variables")

app = Flask(__name__)
app.config['STATIC_FOLDER'] = 'static'

# Create necessary directories
os.makedirs(os.path.join(app.root_path, 'static', 'videos'), exist_ok=True)
os.makedirs(os.path.join(app.root_path, 'static', 'audio'), exist_ok=True)
os.makedirs(os.path.join(app.root_path, 'static', 'images'), exist_ok=True)

# Helper function to create text image without ImageMagick
def create_text_image(text, fontsize=70, width=1280, height=720, bg_color=(0, 0, 0), text_color=(255, 255, 255)):
    img = Image.new('RGB', (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    # Use a default font
    try:
        font = ImageFont.truetype("arial.ttf", fontsize)
    except:
        # Fall back to a system font that should exist on Windows
        try:
            font = ImageFont.truetype("C:\\Windows\\Fonts\\Arial.ttf", fontsize)
        except:
            font = ImageFont.load_default()
    
    # Fix text positioning - newer Pillow versions use different methods
    try:
        # For newer Pillow versions
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    except AttributeError:
        # For older Pillow versions
        text_width, text_height = draw.textsize(text, font=font)
    
    position = ((width - text_width) // 2, (height - text_height) // 2)
    
    # Draw the text
    draw.text(position, text, font=font, fill=text_color)
    
    # Save and return the path
    unique_id = str(uuid.uuid4())[:8]
    img_path = os.path.join(app.root_path, 'static', 'images', f"{unique_id}.png")
    img.save(img_path)
    return img_path

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/list-models')
def list_models():
    try:
        models = genai.list_models()
        return jsonify({
            'success': True,
            'models': [model.name for model in models]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/generate', methods=['POST'])
def generate_trailer():
    try:
        # Get form data
        data = request.json
        title = data.get('title')
        genre = data.get('genre')
        features = data.get('features')
        audience = data.get('audience')
        
        # Generate script using Google Generative AI
        if api_key:
            # Try different model names if one fails
            try:
                model = genai.GenerativeModel('gemini-1.5-pro')
            except Exception as model_error:
                try:
                    model = genai.GenerativeModel('gemini-pro')
                except:
                    try:
                        model = genai.GenerativeModel('gemini-1.0-pro')
                    except:
                        raise Exception(f"Failed to initialize any Gemini model: {str(model_error)}")
            
            prompt = f"""Create an exciting 30-second game trailer script for a {genre} game titled '{title}'. 
            Key features: {features}. 
            Target audience: {audience}.
            The script should be dramatic and engaging, with clear sections for intro, features highlight, and call to action.
            """
            
            response = model.generate_content(prompt)
            script = response.text
        else:
            # Fallback if API key is not available
            script = f"This is a trailer for {title}, an exciting {genre} game with features like {features}, perfect for {audience}."
        
        # Generate audio from script
        unique_id = str(uuid.uuid4())[:8]
        audio_file = os.path.join(app.root_path, 'static', 'audio', f"{unique_id}.mp3")
        tts = gTTS(text=script, lang='en', slow=False)
        tts.save(audio_file)
        
        # Create a simple video with text
        audio_clip = AudioFileClip(audio_file)
        duration = audio_clip.duration
        
        # Create text images instead of TextClip
        title_img = create_text_image(title, fontsize=70)
        title_clip = ImageClip(title_img).set_duration(3)
        
        genre_img = create_text_image(f"Genre: {genre}", fontsize=50)
        genre_clip = ImageClip(genre_img).set_duration(3)
        
        features_lines = features.split('\n')
        features_clips = []
        for line in features_lines:
            if line.strip():  # Skip empty lines
                img_path = create_text_image(line, fontsize=40)
                clip = ImageClip(img_path).set_duration(3)
                features_clips.append(clip)
        
        # Create a call to action
        cta_img = create_text_image("PLAY NOW!", fontsize=80)
        cta_clip = ImageClip(cta_img).set_duration(3)
        
        # Concatenate all clips
        video_clips = [title_clip, genre_clip] + features_clips + [cta_clip]
        video = concatenate_videoclips(video_clips, method="compose")
        
        # Add audio
        final_video = video.set_audio(audio_clip)
        
        # Ensure video is at least as long as audio
        if final_video.duration < audio_clip.duration:
            final_video = final_video.set_duration(audio_clip.duration)
        
        # Save the video
        video_file = os.path.join(app.root_path, 'static', 'videos', f"{unique_id}.mp4")
        final_video.write_videofile(video_file, codec='libx264', fps=24, audio_codec='aac')
        
        # Return the video path and script
        video_path = f"/static/videos/{unique_id}.mp4"
        return jsonify({
            'success': True,
            'video_path': video_path,
            'script': script
        })
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

# Update the server configuration at the bottom of the file
if __name__ == '__main__':
    print("Server starting...")
    print("Open http://127.0.0.1:5000 in your browser")
    try:
        # Use localhost instead of 0.0.0.0 or 127.0.0.1
        app.run(debug=True, host='localhost', port=5000)
    except Exception as e:
        print(f"Failed to start on port 5000: {str(e)}")
        print("Trying alternate port 8080...")
        print("Open http://localhost:8080 in your browser")
        app.run(debug=True, host='localhost', port=8080)