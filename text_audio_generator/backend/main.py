from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from translator import translate_texts
from tts import OUTPUT_DIR, generate_speech_files, publish_to_asterisk_audio


class GenerateRequest(BaseModel):
    text: str = Field(..., min_length=1)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Text cannot be empty.")
        return value


app = FastAPI(
    title="Text Audio Generator",
    description="Translate normal text into English, Hindi, and Kannada speech files.",
    version="1.0.0",
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/audio", StaticFiles(directory=str(OUTPUT_DIR)), name="audio")


@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "POST text to /generate to create English, Hindi, and Kannada audio.",
    }


@app.post("/generate")
def generate(payload: GenerateRequest):
    try:
        translations = translate_texts(payload.text)
        files = generate_speech_files(translations)
        published, asterisk_files = publish_to_asterisk_audio()
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Audio generation failed.") from exc

    return {
        "status": "success",
        "files": files,
        "asterisk_publish": {
            "enabled": True,
            "success": published,
            "files": asterisk_files,
        },
    }
