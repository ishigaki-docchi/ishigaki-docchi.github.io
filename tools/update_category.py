# 部門ごとの更新用スクリプト（全部門共通）
# 使い方: python3 tools/update_category.py 部門 入力.json 2026-12-16
#   部門: soba / yaki / izakaya / yoshoku / chuka / cafe（data/<部門>.json があるもの）
#
# 入力.json（リポジトリには置かない。★・口コミ件数は公開しない）:
# [{"name":"店名","area":"市街地","place":"登野城","rating":4.5,"reviews":179,"place_id":"ChIJ..."}, ...]
#   area  : エリアの絞り込みに使う区分（市街地／白保／宮良／米原・川平／北部 など）
#   place : 地区名。なければ空文字
#   「注目の新顔」の選定に使うので、足切り件数の半分以上の対象店をすべて入れる
#
# ルール（変更しない）
#   ベスト10   : 口コミが部門の足切り件数（data/<部門>.json の min_reviews）以上
#                → ★が高い順 → 同じ★なら口コミ数が多い順 → 上位10店
#                （エリア絞り込み用に、足切り以上の店は全部 items に残す。表示は上位10店）
#   注目の新顔 : 口コミが足切りの半分〜足切り未満、かつ★4.5以上
#                → ★が高い順 → 同じ★なら口コミ数が多い順 → 1店（該当なしなら出さない）
# 出力: data/<部門>.json（順位・店名・エリア・地区・place_idのみ）
import json, sys, datetime, pathlib

PICKUP_MIN_RATING = 4.5
cat, src, asof = sys.argv[1], sys.argv[2], sys.argv[3]
datetime.date.fromisoformat(asof)  # 日付の形式チェック (YYYY-MM-DD)

path = pathlib.Path(__file__).resolve().parent.parent / "data" / f"{cat}.json"
if not path.exists():
    sys.exit(f"部門 {cat} のファイルがありません: {path}")
cur = json.loads(path.read_text(encoding="utf-8"))
min_rev = int(cur["min_reviews"])
pick_min = (min_rev + 1) // 2

rows = json.load(open(src, encoding="utf-8"))
for r in rows:
    for k in ("name", "area", "rating", "reviews"):
        if k not in r:
            sys.exit(f"項目 {k} がありません: {r}")

order = lambda r: (-r["rating"], -r["reviews"])
pub = lambda r: {"name": r["name"], "area": r["area"],
                 "place": r.get("place", ""), "place_id": r.get("place_id", "")}

ranked = sorted([r for r in rows if r["reviews"] >= min_rev], key=order)
if len(ranked) < 10:
    sys.exit(f"対象店が10店に満たないため更新しません（{len(ranked)}店）")
cand = sorted([r for r in rows if pick_min <= r["reviews"] < min_rev
               and r["rating"] >= PICKUP_MIN_RATING], key=order)

out = {k: cur[k] for k in ("category", "label", "min_reviews")}
out["asof"] = asof
out["items"] = [dict(rank=i + 1, **pub(r)) for i, r in enumerate(ranked)]
if cand:
    out["pickup"] = dict(pub(cand[0]), rule=f"口コミ{pick_min}〜{min_rev - 1}件・★{PICKUP_MIN_RATING}以上の店から★最上位の1店")

path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for r in out["items"][:10]:
    print(r["rank"], r["name"])
print("注目の新顔:", out["pickup"]["name"] if cand else "該当なし")
