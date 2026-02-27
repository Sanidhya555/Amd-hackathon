import os

def mock_transcribe(file_path: str) -> str:
    """
    Mock transcription for hackathon demo.
    In production, integrate Whisper or Deepgram API.
    """
    return """Speaker 1: Thanks for joining us today. Can you tell us about your current workflow?

Speaker 2: Sure, we currently use spreadsheets to track everything. It takes about 10 hours per week just to update data manually.

Speaker 1: What would make your life easier?

Speaker 2: If we had automated data sync with Salesforce, that would be amazing. Also, real-time dashboards would help us make faster decisions.

Speaker 1: Are there any other pain points?

Speaker 2: Yes, our team struggles with collaboration. We're using email to share updates, and things get lost. A centralized system would be great.

Speaker 1: What about budget?

Speaker 2: We have about $50k annually for new tools. But we need to see ROI within 6 months."""

# If you have OpenAI API key and want real transcription:
def transcribe_with_whisper(file_path: str) -> str:
    """
    Real transcription using OpenAI Whisper API
    """
    try:
        from openai import OpenAI
        from app.config import settings
        
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        with open(file_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )
        
        return transcript.text
    except Exception as e:
        print(f"Transcription failed: {e}")
        return mock_transcribe(file_path)

# Choose which function to use
def transcribe(file_path: str) -> str:
    """Main transcription function"""
    # For hackathon, use mock by default
    # Change to transcribe_with_whisper if you have API key
    return mock_transcribe(file_path)