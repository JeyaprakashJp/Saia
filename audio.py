import speech_recognition as sr
from pydub import AudioSegment
import os

def audio_file_to_text(file_path):
    if not os.path.exists(file_path):
        raise Exception("File not found")

    # detect format from extension
    ext = file_path.split(".")[-1].lower()

    if ext != "wav":
        wav_file = file_path + ".wav"
        sound = AudioSegment.from_file(file_path)
        sound.export(wav_file, format="wav")
    else:
        wav_file = file_path

    recognizer = sr.Recognizer()

    with sr.AudioFile(wav_file) as source:
        audio_data = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio_data)
        return text.strip()

    except sr.UnknownValueError:
        return "Could not understand audio"

    except sr.RequestError as e:
        return f"API error: {e}"

    finally:
        # remove only if we created it
        if wav_file != file_path and os.path.exists(wav_file):
            os.remove(wav_file)

