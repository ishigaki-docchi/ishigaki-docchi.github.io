# サイト表示の翻訳の抜けを確認する（英語・繁體中文・韓国語）
# 使い方: python3 tools/check_i18n.py
#   data/*.json に出てくる部門名・エリア・地区・種類が data/i18n.json に訳されているかを見る。
#   抜けがあってもサイトは日本語で表示されるだけで壊れない。抜けは報告し、訳を足す。
#   店名の訳（data/names.json）は任意。ない店は日本語名のまま表示される。
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
I = json.loads((ROOT / "data" / "i18n.json").read_text(encoding="utf-8"))
LANGS = [l for l in I["langs"] if l != "ja"]
miss = []

def need(group, word, where):
    if not word:
        return
    t = I.get(group, {}).get(word, {})
    for l in LANGS:
        if not t.get(l):
            miss.append(f"{group}「{word}」の {l} がない（{where}）")

for p in sorted((ROOT / "data").glob("*.json")):
    if p.name in ("i18n.json", "names.json"):
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    need("labels", d.get("category"), p.name)
    rows = d.get("items", []) + ([d["pickup"]] if d.get("pickup") else [])
    for r in rows:
        need("areas", r.get("area"), p.name)
        need("places", r.get("place"), p.name)
        for t in r.get("types", []):
            need("types", t, p.name)
    for t in d.get("types", []):
        need("types", t, p.name)

for l in I["langs"]:
    keys = set(I["ui"]["ja"]) - set(I["ui"].get(l, {}))
    if keys:
        miss.append(f"ui の {l} に {sorted(keys)} がない")
    if len(I["footer"].get(l, [])) < len(I["footer"]["ja"]):
        miss.append(f"footer の {l} が日本語より少ない")

if miss:
    print("翻訳の抜け:")
    print("\n".join(sorted(set(miss))))
    sys.exit(1)
print("翻訳の抜けはありません")
