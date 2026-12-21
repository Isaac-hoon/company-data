"""app/app.html + data.json -> android/app/src/main/assets/index.html (개인 데이터는 넣지 않음)"""
import json, os, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "app" / "app.html").read_text(encoding="utf-8")
data = json.loads((root / "data.json").read_text(encoding="utf-8"))
snap = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
src = "https://raw.githubusercontent.com/Isaac-hoon/company-data/main/data.json"
inj = "window.RADAR_SNAPSHOT=" + snap + ";window.RADAR_DEFAULT_SRC=" + json.dumps(src) + ";"
assert html.count("/*DATA*/") == 1, "placeholder missing"
out = root / "android" / "app" / "src" / "main" / "assets" / "index.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html.replace("/*DATA*/", inj, 1), encoding="utf-8")
print("wrote", out, out.stat().st_size)
