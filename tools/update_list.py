# 種類別一覧の部門（ランキングではない部門）のサイト更新
# 使い方: python3 tools/update_list.py 部門 入力.json 2026-12-16
#   部門は data/<部門>.json に "mode": "list" がある部門（例：taiken）
#
# 入力.json（リポジトリには置かない。口コミ件数は公開しない）:
# [{"name":"店名","area":"市街地","place":"大川","types":["レジン"],"reviews":572,"place_id":"ChIJ..."}, ...]
#   types : 種類（1店に複数可）。data/<部門>.json の "types" に並び順と名前を書いておく
#
# ルール（変更しない）
#   口コミが部門の足切り件数（min_reviews）以上の店だけ載せる → 口コミ数が多い順に並べる
#   ★評価は並び順に使わない。公開データには口コミ件数も★も載せない
# 出力: data/<部門>.json（並び順・名前・エリア・地区・種類・place_idのみ）
import json, sys, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
cat, src, asof = sys.argv[1], sys.argv[2], sys.argv[3]
datetime.date.fromisoformat(asof)
path = ROOT / "data" / f"{cat}.json"
cur = json.loads(path.read_text(encoding="utf-8"))
if cur.get("mode") != "list":
    sys.exit(f"{cat} は種類別一覧の部門ではありません（ランキングの部門は update_category.py を使う）")
types = cur["types"]
rows = json.load(open(src, encoding="utf-8"))
for r in rows:
    for k in ("name", "area", "types", "reviews"):
        if k not in r:
            sys.exit(f"項目 {k} がありません: {r}")
    bad = [t for t in r["types"] if t not in types]
    if bad or not r["types"]:
        sys.exit(f"種類が data/{cat}.json の types にありません: {r['name']} {bad or '（なし）'}")
min_rev = int(cur["min_reviews"])
listed = sorted([r for r in rows if r["reviews"] >= min_rev], key=lambda r: -r["reviews"])
min_items = int(cur.get("min_items", 10))  # 番外編など小さな一覧は data/<部門>.json の min_items で下限を決める
if len(listed) < min_items:
    sys.exit(f"対象が{min_items}に満たないため更新しません（{len(listed)}）")

out = {k: cur[k] for k in ("category", "label", "mode", "min_reviews", "min_items", "types") if k in cur}
out["asof"] = asof
out["items"] = [{"order": i + 1, "name": r["name"], "area": r["area"], "place": r.get("place", ""),
                 "types": [t for t in types if t in r["types"]], "place_id": r.get("place_id", "")}
                for i, r in enumerate(listed)]
path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for t in types:
    names = [x["name"] for x in out["items"] if t in x["types"]]
    print(f"{t}（{len(names)}）: " + "、".join(names))
