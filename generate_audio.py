"""Creates the MP3 files with ElevenLabs. Run on your own computer:
   ELEVENLABS_API_KEY=your_key python3 generate_audio.py
Optional: INTERVIEWER_VOICE and APPLICANT_VOICE (voice IDs). Delete an MP3 to remake it."""
import json, os, re, pathlib, urllib.request
root = pathlib.Path(__file__).parent
key = os.environ["ELEVENLABS_API_KEY"]
voices = {"q": os.environ.get("INTERVIEWER_VOICE", "JBFqnCBsd6RMkjVDRZzb"),
          "a": os.environ.get("APPLICANT_VOICE", "EXAVITQu4vr4xnSDxMaL")}
courses = json.loads((root / "courses.js").read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))
for c in courses:
    sample = {f["key"]: f["sample"] for f in c["fields"]}
    out = root / "audio" / c["id"]
    out.mkdir(parents=True, exist_ok=True)
    for n, item in enumerate(c["questions"], 1):
        for kind, voice in voices.items():
            path = out / f"{n}-{kind}.mp3"
            text = re.sub(r"\{(\w+)\}", lambda m: sample[m[1]], item[kind])
            if not text or path.exists():
                continue
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
                data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2"}).encode(),
                headers={"xi-api-key": key, "Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                path.write_bytes(r.read())
            print("made", path.relative_to(root))
