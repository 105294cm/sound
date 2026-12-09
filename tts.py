import base64, json, os, sys, time, urllib.request, urllib.error

KEY = os.environ["YATING_KEY"]
VOICE = os.environ.get("VOICE", "tai_female_1")
URL = "https://tts.api.yating.tw/v2/speeches/short"
TRIES = 5  # 每段最多試幾次

lines = [l.strip() for l in open("narration.txt", encoding="utf-8") if l.strip()]
os.makedirs("out", exist_ok=True)
failed = []

for i, text in enumerate(lines, 1):
    body = json.dumps({
        "input": {"text": text, "type": "text"},
        "voice": {"model": VOICE, "speed": 1, "pitch": 1, "energy": 1},
        "audioConfig": {"encoding": "LINEAR16", "sampleRate": "16K"},
    }).encode()
    audio = None
    for t in range(1, TRIES + 1):
        req = urllib.request.Request(URL, data=body,
                                     headers={"key": KEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                audio = json.load(r)["audioContent"]
            break
        except urllib.error.HTTPError as e:
            msg = f"HTTP {e.code}"
            if e.code in (400, 401):  # 參數或 key 錯誤，重試也沒用
                print(f"第 {i} 段失敗：{msg} {e.read().decode()[:300]}")
                break
        except Exception as e:
            msg = repr(e)
        wait = 15 * t
        print(f"第 {i} 段第 {t} 次失敗（{msg}），{wait} 秒後重試")
        time.sleep(wait)
    if audio is None:
        failed.append(i)
        continue
    with open(f"out/{i:02d}.wav", "wb") as f:
        f.write(base64.b64decode(audio))
    print(f"{i:02d}.wav 完成：{text[:20]}")

if failed:
    print(f"以下段落沒有成功：{failed}")
    sys.exit(1)
