import base64, json, os, urllib.request, urllib.error

KEY = os.environ["YATING_KEY"]
VOICE = os.environ.get("VOICE", "zh_en_female_1")
URL = "https://tts.api.yating.tw/v2/speeches/short"

lines = [l.strip() for l in open("narration.txt", encoding="utf-8") if l.strip()]
os.makedirs("out", exist_ok=True)

for i, text in enumerate(lines, 1):
    body = json.dumps({
        "input": {"text": text, "type": "text"},
        "voice": {"model": VOICE, "speed": 1, "pitch": 1, "energy": 1},
        "audioConfig": {"encoding": "LINEAR16", "sampleRate": "22K"},
    }).encode()
    req = urllib.request.Request(URL, data=body,
                                 headers={"key": KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=150) as r:
            audio = json.load(r)["audioContent"]
    except urllib.error.HTTPError as e:
        print(f"第 {i} 段失敗：HTTP {e.code} {e.read().decode()}")
        raise
    with open(f"out/{i:02d}.wav", "wb") as f:
        f.write(base64.b64decode(audio))
    print(f"{i:02d}.wav 完成：{text[:20]}")
