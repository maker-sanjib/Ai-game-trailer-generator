# AI Game Trailer Generator

An AI-powered tool that generates engaging game trailers using text-to-speech, video generation, and background music.

## Features

- Generate game trailers from text descriptions
- AI-powered narration using text-to-speech
- Background music integration
- Web interface for easy input
- Customizable trailer styles

## Setup

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```
4. Run the application:
   ```bash
   python app.py
   ```

## Usage

1. Open your browser and navigate to `http://localhost:5000`
2. Enter your game details:
   - Game title
   - Genre
   - Key features
   - Target audience
3. Click "Generate Trailer" to create your game trailer

## Requirements

- Python 3.7+
- OpenAI API key
- Internet connection for API calls 