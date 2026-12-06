# 使い方: python3 build.py data_private.json "2026年12月6日"
# 公開ページには順位・店名・エリア・Googleマップへのリンクだけを載せる（★・口コミ件数・営業時間は載せない）
import json,sys,html
rows=json.load(open(sys.argv[1])); asof=sys.argv[2]
CATS=[("soba","そば・レストラン",100),("yaki","焼肉・ステーキ",100),("izakaya","居酒屋",100),("yoshoku","イタリアン・ビストロ・フレンチ",50),("chuka","町中華・定食",100),("cafe","カフェ",100)]
out={}
for k,l,cut in CATS:
  r=[x for x in rows if x[0]==k and x[4]>=cut]
  r.sort(key=lambda x:(-x[3],-x[4]))
  out[k]=[{"n":x[1],"a":x[2],"id":x[5]} for x in r]
E=html.escape
def q(s): 
  import urllib.parse; return urllib.parse.quote(s)
tabs="".join(f'<button data-c="{k}" aria-pressed="{"true" if i==0 else "false"}">{E(l)}</button>' for i,(k,l,c) in enumerate(CATS))
secs=""
data_js=json.dumps({k:out[k] for k,_,_ in CATS},ensure_ascii=False).replace("</","<\\/")
cuts_js=json.dumps({k:[l,c] for k,l,c in CATS},ensure_ascii=False)
page=f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>石垣島グルメ ベスト10｜石垣島、どっち？</title>
<meta name="description" content="石垣島のそば・レストラン・焼肉・居酒屋・イタリアン・町中華・定食・カフェのベスト10。Googleマップの評価をもとに毎週更新。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@700;900&family=Noto+Sans+JP:wght@400;700&display=swap" rel="stylesheet">
<style>
:root{{--bg:#f6f1e4;--card:#fffdf6;--ink:#18261f;--sub:#5b6a61;--green:#1f3b2d;--cream:#f3ead2;--sun:#f08a2c;--line:#e2d9c2}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f1d17;--card:#172a21;--ink:#efe8d6;--sub:#a9b5ad;--line:#2a4236}}}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Noto Sans JP",system-ui,sans-serif}}
.wrap{{max-width:720px;margin:0 auto;padding:0 16px}}
header{{background:var(--green);color:var(--cream);padding:28px 0 24px;position:relative;overflow:hidden}}
header::after{{content:"";position:absolute;right:-40px;top:-40px;width:170px;height:170px;border-radius:50%;background:radial-gradient(#ffc36b,#f08a2c)}}
.brand{{font-size:14px;opacity:.9;position:relative;z-index:1}}
h1{{font:900 clamp(32px,9vw,46px)/1.1 "Zen Maru Gothic",sans-serif;margin:10px 0;position:relative;z-index:1}}
.asof{{font-size:14px;opacity:.85;position:relative;z-index:1}}
nav{{display:flex;gap:8px;overflow-x:auto;padding:14px 0}}
nav button{{flex:none;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:700 15px "Noto Sans JP",sans-serif;cursor:pointer}}
nav button[aria-pressed=true]{{background:var(--sun);border-color:var(--sun);color:#1c1206}}
h2{{font:900 24px/1.3 "Zen Maru Gothic",sans-serif;margin:8px 0 2px}}.cut{{margin:0 0 10px;font-size:13px;color:var(--sub)}}
ol{{list-style:none;padding:0;margin:0;display:grid;gap:8px}}
li{{display:grid;grid-template-columns:48px 1fr auto;gap:12px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px}}
.rk{{font:900 26px "Zen Maru Gothic",sans-serif;text-align:center}}.rk.top{{color:var(--sun)}}
.nm{{font-weight:700;font-size:17px;line-height:1.35;overflow-wrap:anywhere}}.nm small{{display:block;font-weight:400;font-size:13px;color:var(--sub)}}
li a{{color:var(--sun);font-weight:700;font-size:14px;text-decoration:none;padding:8px}}
.areas{{padding-top:0}}.areas button{{min-height:40px;font-size:14px}}.areas button[aria-pressed=true]{{background:var(--green);border-color:var(--green);color:var(--cream)}}
footer{{margin:28px 0 40px;font-size:13px;color:var(--sub)}}footer p{{margin:6px 0}}footer a{{color:var(--sun)}}
</style></head><body>
<header><div class="wrap"><div class="brand">石垣島、どっち？</div><h1>石垣島グルメ<br>ベスト10</h1><div class="asof">{E(asof)}時点・毎週水曜更新</div></div></header>
<main class="wrap"><nav role="group" aria-label="部門" id="cats">{tabs}</nav><nav role="group" aria-label="エリア" id="areas" class="areas"></nav><section class="cat"><h2 id="h"></h2><p class="cut" id="cut"></p><ol id="list"></ol><p class="cut" id="note"></p></section></main>
<footer class="wrap">
<p>ルール：Googleマップの評価が高い順（同じ評価なら口コミ数が多い順）。部門ごとに口コミ件数で足切り（イタリアン・ビストロ・フレンチは50件、他は100件以上）。1店は1部門のみ（Googleマップのジャンルで決める。表示ジャンルが「定食屋」の店は「町中華・定食」、先頭が「レストラン」だけの店と、そば・和食の店は「そば・レストラン」）。</p>
<p>出典：Googleマップ（{E(asof)}時点）をもとに独自集計。営業日・営業時間は来店前に各店の最新情報をご確認ください。</p>
<p>※運営者と関係のある店舗がランキングに入っている場合があります（順位は全店同一ルールで算出）。</p>
<p>Instagram：<a href="https://www.instagram.com/ishigaki_docchi/">@ishigaki_docchi</a></p>
</footer>
<script>{{const D={data_js},C={cuts_js},A=["全域","市街地","白保","米原・川平","北部（伊原間・平久保）"];let cat="soba",area="全域";
const esc=t=>String(t).replace(/[&<>"']/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
function render(){{const [l,c]=C[cat];const r=D[cat].filter(d=>area==="全域"||d.a===area).slice(0,10);
document.querySelectorAll("#cats button").forEach(x=>x.setAttribute("aria-pressed",x.dataset.c===cat));
document.getElementById("areas").innerHTML=A.map(a=>`<button data-a="${{a}}" aria-pressed="${{a===area}}">${{a}}</button>`).join("");
document.getElementById("h").textContent=`石垣島 ${{l}} ベスト${{r.length}}`+(area==="全域"?"":`（${{area}}）`);
document.getElementById("cut").textContent=`対象：Googleマップの口コミ${{c}}件以上の店`;
document.getElementById("list").innerHTML=r.map((d,j)=>`<li><span class="rk${{j<3?" top":""}}">${{j+1}}</span><span class="nm">${{esc(d.n)}}<small>${{esc(d.a)}}</small></span><a href="https://www.google.com/maps/search/?api=1&amp;query=${{encodeURIComponent(d.n+" 石垣")}}&amp;query_place_id=${{esc(d.id)}}" target="_blank" rel="noopener">地図</a></li>`).join("");
document.getElementById("note").textContent=r.length?"":"このエリアに対象店はありません";
try{{history.replaceState(null,"","#"+cat)}}catch(e){{}}}}
document.getElementById("cats").addEventListener("click",e=>{{const b=e.target.closest("button");if(b){{cat=b.dataset.c;render()}}}});
document.getElementById("areas").addEventListener("click",e=>{{const b=e.target.closest("button");if(b){{area=b.dataset.a;render()}}}});
const h=location.hash.slice(1);if(C[h])cat=h;render()}}</script>
</body></html>'''
open("index.html","w").write(page)
print({k:len(v) for k,v in out.items()})
