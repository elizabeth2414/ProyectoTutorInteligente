import os
import json
from vosk import Model, KaldiRecognizer
import sounddevice as sd

SAMPLE_RATE = 16000

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "..", "ai_models", "vosk", "vosk-model-small-es-0.42")
)

def main():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"No se encontró el modelo en: {MODEL_PATH}")

    print("Cargando modelo...\n")
    model = Model(MODEL_PATH)
    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    print("Modelo cargado. Habla por el micrófono... (Ctrl + C para salir)\n")

    def callback(indata, frames, time, status):
        if status:
            print("Estado del micrófono:", status)

        # ESTA ES LA LÍNEA CORRECTA EN WINDOWS
        audio_bytes = bytes(indata)

        if recognizer.AcceptWaveform(audio_bytes):
            result = json.loads(recognizer.Result())
            text = result.get("text", "")
            if text:
                print("➡️  Texto:", text)

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=callback
    ):
        while True:
            pass

if __name__ == "__main__":
    main()
