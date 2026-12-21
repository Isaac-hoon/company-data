"""개인 데이터(radar-personal.json)를 동기화 키로 암호화해 personal.enc.json을 만든다.
사용: python3 tools/encrypt_personal.py <입력 json> <출력 json>   (키는 환경변수 RADAR_SYNC_KEY)
형식: AES-256-GCM, 키는 PBKDF2-HMAC-SHA256(정규화한 동기화 키, salt, 150000회). 앱(app/app.html)이 같은 방식으로 복호화한다."""
import base64, json, os, re, sys, datetime
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ITER = 150000
def norm(k): return re.sub(r"[^0-9A-Za-z]", "", k).upper()

def main():
    key = os.environ.get("RADAR_SYNC_KEY", "")
    if len(norm(key)) < 16: sys.exit("RADAR_SYNC_KEY가 없거나 너무 짧습니다")
    src, dst = sys.argv[1], sys.argv[2]
    data = json.load(open(src, encoding="utf-8"))
    for k in ("career", "plans", "feedback"):
        if k not in data: sys.exit("입력에 %s가 없습니다" % k)
    data.setdefault("exportedAt", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    salt, iv = os.urandom(16), os.urandom(12)
    dk = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(norm(key).encode())
    ct = AESGCM(dk).encrypt(iv, json.dumps(data, ensure_ascii=False).encode("utf-8"), None)
    b = lambda x: base64.b64encode(x).decode()
    out = {"v": 1, "alg": "AES-256-GCM", "kdf": "PBKDF2-SHA256", "iter": ITER, "salt": b(salt), "iv": b(iv), "ct": b(ct), "exportedAt": data["exportedAt"]}
    json.dump(out, open(dst, "w", encoding="utf-8"))
    print("wrote", dst, len(out["ct"]))

if __name__ == "__main__":
    main()
