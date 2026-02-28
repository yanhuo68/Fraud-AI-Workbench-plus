import os
import tempfile
import logging
from pathlib import Path
from openai import OpenAI
from pydub import AudioSegment
from pydub.utils import make_chunks
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

def transcribe_media(file_path: Path) -> str:
    """
    Transcribes audio/video file using OpenAI Whisper model.
    Handles files larger than 25MB by chunking them.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables.")

    client = OpenAI(api_key=api_key)

    logger.info(f"Processing media for transcription: {file_path}")
    
    try:
        # 1. Load the media file using pydub (handles extraction from video)
        audio = AudioSegment.from_file(str(file_path))
        
        # 2. Define chunk length (10 minutes = 600,000 ms)
        # This is safe for the 25MB Whisper limit.
        chunk_length_ms = 10 * 60 * 1000 
        chunks = make_chunks(audio, chunk_length_ms)
        
        full_transcript = []
        
        # 3. Process segments
        for i, chunk in enumerate(chunks):
            logger.info(f"Transcribing segment {i+1}/{len(chunks)}...")
            
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                chunk.export(tmp.name, format="mp3", bitrate="128k")
                tmp_name = tmp.name
            
            try:
                with open(tmp_name, "rb") as audio_file:
                    transcript_chunk = client.audio.transcriptions.create(
                        model="whisper-1", 
                        file=audio_file,
                        response_format="text"
                    )
                    full_transcript.append(transcript_chunk.strip())
            finally:
                if os.path.exists(tmp_name):
                    os.remove(tmp_name)

        return " ".join(full_transcript)

    except Exception as e:
        logger.error(f"Transcription failed for {file_path}: {e}")
        raise e
