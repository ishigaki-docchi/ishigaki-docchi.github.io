# 部門ごとのサイト更新（全部門共通）
# 使い方: python3 tools/update_category.py 部門 入力.json 2026-12-16
#   部門は tools/categories.json のキー（soba / yaki / izakaya / yoshoku / chuka / cafe / beach / hotel / yado）
#
# 入力.json（リポジトリには置かない。★・口コミ件数は公開しない）:
# [{"name":"店名","area":"市街地","place":"登野城","rating":4.5,"reviews":179,"place_id":"ChIJ..."}, ...]
#   area  : エリアの絞り込みに使う区分（市街地／白保／宮良／大浜／米原・川平／西部／北部 など）
#   place : 地区名。なければ空文字
#   「注目の新顔」の選定に使うので、足切り件数の半分以上の対象をすべて入れる
# ルールは tools/ranking.py の compute() を参照。
# 出力: data/<部門>.json（順位・名前・エリア・地区・place_idのみ）
import json, sys
from ranking import load_meta, load_rows, compute, public, check_date

cat, src, asof = sys.argv[1], sys.argv[2], sys.argv[3]
check_date(asof)
path, cur = load_meta(cat)
meta, ranked, pick, rule = compute(cat, load_rows(src))
if len(ranked) < 10:
    sys.exit(f"対象が10に満たないため更新しません（{len(ranked)}）")

out = {k: cur[k] for k in ("category", "label", "min_reviews")}
out["asof"] = asof
# エリア絞り込み用に、足切り以上はすべて残す（表示は上位10）
out["items"] = [dict(rank=i + 1, **public(r)) for i, r in enumerate(ranked)]
if pick:
    out["pickup"] = dict(public(pick), rule=rule.replace("から選出", "から★最上位の1つ"))
path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for r in out["items"][:10]:
    print(r["rank"], r["name"])
print("注目の新顔:", pick["name"] if pick else "該当なし")
