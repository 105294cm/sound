import base64, json, os, sys, time, urllib.request, urllib.error

# ===== 可以修改的設定 =====
VOICE = "zh_en_female_1"   # 聲音代碼：zh_en_female_1 雅婷、zh_en_female_2 意晴、zh_en_male_1 家豪、zh_en_male_2 志明、tai_female_1、tai_female_2、tai_male_1 為台語
SPEED = 1                  # 0.5–1.5
PITCH = 1                  # 0.5–1.5
TRIES = 5                  # 每段最多試幾次
# ========================

KEY = os.environ["YATING_KEY"]
URL = "https://tts.api.yating.tw/v2/speeches/short"
SAMPLE_RATE = "16K" if VOICE.startswith("tai_") else "22K"  # 台語聲音只支援 16K，自動切換

lines = [l.strip() for l in open("narration.txt", encoding="utf-8") if l.strip()]
os.makedirs("out", exist_ok=True)
failed = []
print(f"共 {len(lines)} 段，聲音 {VOICE}，音質 {SAMPLE_RATE}")

for i, text in enumerate(lines, 1):
    body = json.dumps({
        "input": {"text": text, "type": "text"},
        "voice": {"model": VOICE, "speed": SPEED, "pitch": PITCH, "energy": 1},
        "audioConfig": {"encoding": "LINEAR16", "sampleRate": SAMPLE_RATE},
    }).encode()
    audio = None
    for t in range(1, TRIES + 1):
        print(f"第 {i} 段第 {t} 次送出…")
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
        if t < TRIES:
            wait = 15 * t
            print(f"第 {i} 段第 {t} 次失敗（{msg}），{wait} 秒後重試")
            time.sleep(wait)
        else:
            print(f"第 {i} 段第 {t} 次失敗（{msg}），放棄這段")
    if audio is None:
        failed.append(i)
        continue
    with open(f"out/{i:02d}.wav", "wb") as f:
        f.write(base64.b64decode(audio))
    print(f"{i:02d}.wav 完成：{text[:20]}")

if failed:
    print(f"以下段落沒有成功：{failed}")
    sys.exit(1)
print("全部完成")
