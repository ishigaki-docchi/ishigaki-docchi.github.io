# そば部門の週次更新用スクリプト
# 使い方: python3 tools/update_soba.py 入力.json 2026-12-16
#
# 入力.json（リポジトリには置かない。★・口コミ件数は公開しない）:
# [{"name":"やまむらし","area":"白保","place":"","rating":4.8,"reviews":107,"place_id":"ChIJ..."}, ...]
#   area  : エリアの絞り込みに使う区分（市街地／白保／宮良／米原・川平／北部 など）
#   place : 地区名（例：平久保、伊原間、登野城）。なければ空文字
#   口コミ50件以上の対象店をすべて入れる（注目の新顔の選定に使う）
#
# ルール（変更しない）
#   ベスト10   : 口コミ100件以上 → ★が高い順 → 同じ★なら口コミ数が多い順 → 上位10店
#   注目の新顔 : 口コミ50〜99件かつ★4.5以上 → ★が高い順 → 同じ★なら口コミ数が多い順 → 1店（該当なしなら出さない）
# 出力: data/soba.json（順位・店名・エリア・地区・place_idのみ）
import json, sys, datetime, pathlib

MIN_REVIEWS = 100
PICKUP_MIN_REVIEWS, PICKUP_MIN_RATING = 50, 4.5
src, asof = sys.argv[1], sys.argv[2]
datetime.date.fromisoformat(asof)  # 日付の形式チェック (YYYY-MM-DD)

rows = json.load(open(src, encoding="utf-8"))
for r in rows:
    for k in ("name", "area", "rating", "reviews"):
        if k not in r:
            sys.exit(f"項目 {k} がありません: {r}")

order = lambda r: (-r["rating"], -r["reviews"])
pub = lambda r: {"name": r["name"], "area": r["area"],
                 "place": r.get("place", ""), "place_id": r.get("place_id", "")}

top = sorted([r for r in rows if r["reviews"] >= MIN_REVIEWS], key=order)[:10]
if len(top) < 10:
    sys.exit(f"対象店が10店に満たないため更新しません（{len(top)}店）")

cand = sorted([r for r in rows if PICKUP_MIN_REVIEWS <= r["reviews"] < MIN_REVIEWS
               and r["rating"] >= PICKUP_MIN_RATING], key=order)

out = {
    "category": "soba",
    "label": "そば",
    "min_reviews": MIN_REVIEWS,
    "asof": asof,
    "items": [dict(rank=i + 1, **pub(r)) for i, r in enumerate(top)],
}
if cand:
    out["pickup"] = dict(pub(cand[0]), rule=f"口コミ{PICKUP_MIN_REVIEWS}〜{MIN_REVIEWS - 1}件・★{PICKUP_MIN_RATING}以上の店から★最上位の1店")

path = pathlib.Path(__file__).resolve().parent.parent / "data" / "soba.json"
path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for r in out["items"]:
    print(r["rank"], r["name"])
print("注目の新顔:", out["pickup"]["name"] if cand else "該当なし")
