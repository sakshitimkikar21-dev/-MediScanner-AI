from gtts import gTTS
import os
import uuid

def text_to_speech(text, lang, static_folder):
    lang_map = {
        'English': 'en',
        'Hindi': 'hi',
        'Marathi': 'mr'
    }
    
    try:
        tts = gTTS(text=text, lang=lang_map.get(lang, 'en'))
        filename = f"voice_{uuid.uuid4().hex}.mp3"
        filepath = os.path.join(static_folder, 'uploads', filename)
        tts.save(filepath)
        return filename
    except Exception as e:
        print(f"TTS Error: {e}")
        return None
