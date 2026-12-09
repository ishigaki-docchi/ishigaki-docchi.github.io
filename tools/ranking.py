# 順位の計算（全部門共通）。update_category.py と make_post.py の両方がこれを使うので、
# サイトとInstagram投稿の順位は必ず一致する。
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
PICKUP_MIN_RATING = 4.5


def load_meta(cat):
    path = ROOT / "data" / f"{cat}.json"
    if not path.exists():
        raise SystemExit(f"部門 {cat} のファイルがありません: {path}")
    return path, json.loads(path.read_text(encoding="utf-8"))


def load_rows(src):
    rows = json.load(open(src, encoding="utf-8"))
    for r in rows:
        for k in ("name", "area", "rating", "reviews"):
            if k not in r:
                raise SystemExit(f"項目 {k} がありません: {r}")
    return rows


def compute(cat, rows):
    """ルール（変更しない）
    ベスト10   : 口コミが部門の足切り件数（min_reviews）以上 → ★が高い順 → 同じ★なら口コミ数が多い順
    注目の新顔 : 口コミが足切りの半分〜足切り未満、かつ★4.5以上 → 同じ並べ方で1つ（該当なしなら None）
    """
    _, meta = load_meta(cat)
    min_rev = int(meta["min_reviews"])
    pick_min = (min_rev + 1) // 2
    order = lambda r: (-r["rating"], -r["reviews"])
    ranked = sorted([r for r in rows if r["reviews"] >= min_rev], key=order)
    cand = sorted([r for r in rows if pick_min <= r["reviews"] < min_rev
                   and r["rating"] >= PICKUP_MIN_RATING], key=order)
    rule = f"口コミ{pick_min}〜{min_rev - 1}件・★{PICKUP_MIN_RATING}以上から選出"
    return meta, ranked, (cand[0] if cand else None), rule


def public(r):
    return {"name": r["name"], "area": r["area"],
            "place": r.get("place", ""), "place_id": r.get("place_id", "")}


def check_date(asof):
    datetime.date.fromisoformat(asof)


def published_labels(include=None):
    """items が空でない部門の label（data/*.json の並び順は categories.json の順）。include の部門は空でも含める"""
    cats = json.loads((ROOT / "tools" / "categories.json").read_text(encoding="utf-8"))
    out = []
    for k in cats:
        p = ROOT / "data" / f"{k}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("items") or k == include:
            out.append((k, d["label"]))
    return out
