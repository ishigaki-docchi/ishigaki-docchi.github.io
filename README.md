# 石垣島、どっち？ グルメベスト10

公開サイト: https://ishigaki-docchi.github.io/

## しくみ
- `index.html` は表示だけを担当し、順位データは `data/<部門>.json` から読み込みます。
- 部門: `soba`（そば）、`yaki`（焼肉・ステーキ）、`izakaya`（居酒屋）、`yoshoku`（イタリアン・ビストロ・フレンチ）、`chuka`（町中華・定食）、`cafe`（カフェ）
- 各ファイルの `asof`（YYYY-MM-DD）が、その部門の「○月○日時点」として表示されます。
- 公開データには ★評価・口コミ件数・営業時間を載せません（順位・店名・エリア・地区・Googleマップのplace_idのみ）。

## 更新のしかた（全部門共通）
```
python3 tools/update_category.py 部門 入力.json 2026-12-16
```
- 入力.json はリポジトリに置きません（★と口コミ件数を含むため）。書式は `tools/update_category.py` の冒頭を参照。
- ベスト10：口コミが部門の足切り件数（`min_reviews`）以上 → ★が高い順 → 同じ★なら口コミ数が多い順。
- 注目の新顔（`pickup`、ベスト10とは別枠）：口コミが足切りの半分〜足切り未満、かつ★4.5以上 → ★が高い順 → 同じ★なら口コミ数が多い順 → 1店。該当なしなら表示しない。

## そば部門の週次更新
Instagramの週次投稿が成功した週だけ、同じ内容で更新します（`tools/update_soba.py 入力.json 日付` は `update_category.py soba` と同じ）。
