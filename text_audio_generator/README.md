# Text Audio Generator

Standalone FastAPI service for converting one text input into English, Hindi, and Kannada speech audio files.

This project is separate from the existing Asterisk/SIP backend.

## Setup

Use Python 3.10 or newer if available. This project also works on the Python 3.8 runtime currently installed on this Windows machine.

```powershell
cd "C:\Users\Sabin sathi\Downloads\demooo\text_audio_generator\backend"
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8010
```

Or from Command Prompt:

```cmd
cd "C:\Users\Sabin sathi\Downloads\demooo\text_audio_generator\backend"
run_server.bat
```

## Generate Audio

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8010/generate `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"text":"Take medicine at 8 PM"}'
```

From Command Prompt:

```cmd
test_generate.bat
```

## Publish Audio To Asterisk 5000

After generating audio, the API automatically copies the WAV files into the Asterisk custom audio folder:

```text
backend\docker-asterisk\audio\message_en.wav
backend\docker-asterisk\audio\message_hi.wav
backend\docker-asterisk\audio\message_kn.wav
```

The manual publish command is still available if you want to copy the current files again:

```cmd
publish_to_asterisk.bat
```

Then call `5000` from Zoiper and press:

```text
1 = English message
2 = Kannada message
3 = Hindi message
```

Expected response:

```json
{
  "status": "success",
  "files": {
    "english": "output_audio/output_en.mp3",
    "hindi": "output_audio/output_hi.mp3",
    "kannada": "output_audio/output_kn.mp3"
  }
}
```

Files are saved in:

```text
text_audio_generator\output_audio
```

You can open generated files through:

```text
http://127.0.0.1:8010/audio/output_en.mp3
http://127.0.0.1:8010/audio/output_hi.mp3
http://127.0.0.1:8010/audio/output_kn.mp3
```
