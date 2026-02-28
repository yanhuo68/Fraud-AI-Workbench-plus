import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
from rag_sql.media_transcriber import transcribe_media
import os

def test_transcribe_media(tmp_path):
    # Create a dummy audio file
    audio_file = tmp_path / "test_audio.mp3"
    audio_file.write_bytes(b"fake audio content")
    
    # Mock pydub and OpenAI client
    with patch("rag_sql.media_transcriber.AudioSegment") as MockAudio, \
         patch("rag_sql.media_transcriber.make_chunks") as MockChunks, \
         patch("rag_sql.media_transcriber.OpenAI") as MockOpenAI:
        
        # Mock AudioSegment behavior
        mock_audio = MockAudio.from_file.return_value
        MockChunks.return_value = [mock_audio] # One chunk
        
        # Mock OpenAI behavior
        mock_client = MockOpenAI.return_value
        mock_client.audio.transcriptions.create.return_value = "This is a transcribed text."
        
        # Set dummy API key
        with patch.dict(os.environ, {"OPENAI_API_KEY": "dummy-key"}):
            transcript = transcribe_media(audio_file)
            
            assert transcript == "This is a transcribed text."
            mock_client.audio.transcriptions.create.assert_called_once()
            
def test_transcribe_media_no_key(tmp_path):
    audio_file = tmp_path / "test.mp3"
    
    # Ensure no API key
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="OPENAI_API_KEY not found"):
            transcribe_media(audio_file)
