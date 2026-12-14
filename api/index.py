import io
import edge_tts
from gtts import gTTS
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class TtsReq(BaseModel):
    text: str
    voice: str = "bn-BD-NabanitaNeural"
    lang: str = "bn-BD"

@app.get("/")
@app.get("/{full_path:path}")
def home(full_path: str = ""):
    return {"status": "ok", "path": full_path}

@app.post("/")
@app.post("/{full_path:path}")
async def tts_endpoint(req: TtsReq, full_path: str = ""):
    txt = (req.text or "").strip()
    if not txt:
        return Response(status_code=400)
    v = req.voice if ("Neural" in (req.voice or "")) else "bn-BD-NabanitaNeural"
    try:
        comm = edge_tts.Communicate(txt, v)
        buf = io.BytesIO()
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                buf.write(chunk["data"])
        if buf.getvalue():
            return Response(content=buf.getvalue(), media_type="audio/mpeg")
    except Exception:
        pass
    fb = io.BytesIO()
    gTTS(text=txt, lang="bn").write_to_fp(fb)
    return Response(content=fb.getvalue(), media_type="audio/mpeg")
