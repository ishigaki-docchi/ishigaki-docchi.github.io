# Instagram投稿一式（カルーセル画像・リール動画・キャプション）を作る（全部門共通）
# 使い方: python3 tools/make_post.py 部門 入力.json 2026-12-16 出力フォルダ
#   入力.json は update_category.py と同じもの（リポジトリには置かない）
#   順位は tools/ranking.py で計算するので、サイトの順位と必ず一致する
# 出力:
#   出力フォルダ/carousel_01.png …（1080×1350、新顔がある日は9枚、ない日は8枚）
#   出力フォルダ/reel.mp4（1080×1920・30fps・無音、約23〜26秒）
#   出力フォルダ/caption.txt（カルーセルとリールで共通）
#   出力フォルダ/summary.json（報告用。★・口コミ件数を含むので公開しない）
# 必要なもの: Python の playwright（chromium）、ffmpeg、フォント Noto Sans CJK JP
import json, sys, os, subprocess, datetime, pathlib
from ranking import ROOT, compute, load_rows, check_date, published_labels

cat, src, asof, outdir = sys.argv[1:5]
check_date(asof)
out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
cfg = json.loads((ROOT / "tools" / "categories.json").read_text(encoding="utf-8"))[cat]
meta, ranked, pick, rule = compute(cat, load_rows(src))
if len(ranked) < 10:
    sys.exit(f"対象が10に満たないため作りません（{len(ranked)}）")
top = ranked[:10]
d = datetime.date.fromisoformat(asof)
date_jp = f"{d.year}年{d.month}月{d.day}日"
area = lambda r: f'{r["area"]}：{r["place"]}' if r.get("place") else r["area"]
labels = published_labels(include=cat)
others = [l for k, l in labels if k != cat]
unit = cfg["unit"]
opw = cfg.get("operator_word", "店舗")
operator_note = "" if cfg.get("no_operator_note") else f"※運営者と関係のある{opw}がランキングに入っている場合があります（順位は全{opw}同一ルールで算出）。"
rules = [f"Googleマップの評価が高い順（同じ評価なら口コミ数が多い順）",
         f"口コミ{meta['min_reviews']}件以上が対象",
         f"注目の新顔：{rule}（ベスト10とは別枠）"]
P = {"title": cfg["title"], "date_jp": date_jp, "n_cats": len(labels), "others": others,
     "items": [[r["name"], area(r)] for r in top], "pickup": [pick["name"], area(pick)] if pick else None,
     "pick_rule": rule, "rules": rules, "note": cfg["note"], "operator_note": operator_note}

from playwright.sync_api import sync_playwright
url = (ROOT / "tools" / "post.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch()
    # カルーセル
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto(url); pg.evaluate("p=>{window.P=p;setup('slide')}", P); pg.wait_for_timeout(300)
    n = pg.evaluate("nslides()")
    for i in range(n):
        pg.evaluate(f"slide({i})"); pg.wait_for_timeout(50)
        pg.screenshot(path=str(out / f"carousel_{i+1:02d}.png"))
    # リール
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(url); pg.evaluate("p=>{window.P=p;setup('reel')}", P); pg.wait_for_timeout(300)
    FPS = 30; dur = pg.evaluate("reelDur()"); frames = int(dur * FPS)
    tmp = out / "reel_tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    for i in range(frames):
        pg.evaluate(f"render({i / FPS})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
    ff.stdin.close(); rc = ff.wait(); b.close()
if rc != 0:
    sys.exit("リール動画の書き出しに失敗しました")
os.replace(tmp, out / "reel.mp4")

lines = [f"【石垣島 {cfg['title']} ベスト10｜{date_jp}更新】"]
lines += [f"{i+1}位 {r['name']}（{area(r)}）" for i, r in enumerate(top)]
if pick:
    lines.append(f"★注目の新顔：{pick['name']}（{area(pick)}）　※ベスト10とは別枠")
lines += [f"▶ルール：Googleマップの評価が高い順（同評価は口コミ数順）／口コミ{meta['min_reviews']}件以上が対象",
          f"▶注目の新顔：{rule}" if pick else None,
          f"▶出典：Googleマップ（{date_jp}時点）をもとに独自集計",
          f"▶ほかの部門のベスト10も公開中：{'／'.join(others)}",
          "　プロフィールのリンク（ishigaki-docchi.github.io）からどうぞ",
          operator_note or None, cfg["note"],
          "あなたの推しはどっち？コメントで教えてください", cfg["tags"]]
(out / "caption.txt").write_text("\n".join(l for l in lines if l) + "\n", encoding="utf-8")
(out / "summary.json").write_text(json.dumps({
    "category": cat, "asof": asof, "slides": n, "reel_seconds": round(dur, 1),
    "top10": [{k: r.get(k) for k in ("name", "area", "place", "rating", "reviews")} for r in top],
    "pickup": {k: pick.get(k) for k in ("name", "area", "place", "rating", "reviews")} if pick else None,
}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"カルーセル {n}枚・リール {dur:.1f}秒・キャプションを {out} に書き出しました")
for i, r in enumerate(top):
    print(i + 1, r["name"])
print("注目の新顔:", pick["name"] if pick else "該当なし")
