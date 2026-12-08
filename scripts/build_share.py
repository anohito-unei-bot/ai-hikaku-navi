#!/usr/bin/env python3
"""AI診断の「Xでシェア」用の素材を作る（会社ロゴは使わない。文字と図形だけ）。

  python3 scripts/build_share.py

- public/og/<id>.png            … 1200x630 の結果画像（OGP・保存用）
- public/diagnose/r/<id>.html   … 共有用のリンク先（/diagnose/r/<id>。noindex、og/twitterメタ付き）
対象のAIは public/index.html の AIS から読む（診断の候補にならない duet / grokbot は除く）。
AIを足した・名前を変えたときは、このスクリプトを再実行してコミットする。
必要：Pillow、Noto Sans CJK JP（Bold/Black）。
"""
import re, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
SITE = 'https://aicomparenavi.com'
SKIP = {'duet', 'grokbot'}
FONT_CANDIDATES = [
    '/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc',
    '/usr/share/fonts/noto-cjk/NotoSansCJK-%s.ttc',
    '/usr/share/fonts/truetype/noto/NotoSansCJK-%s.ttc',
]

def font(weight, size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p % weight):
            return ImageFont.truetype(p % weight, size, index=0)  # index 0 = JP
    sys.exit('Noto Sans CJK JP が見つかりません')

def load_ais():
    s = open(os.path.join(PUB, 'index.html'), encoding='utf8').read()
    i = s.index('const AIS=[')
    j = s.index('\nconst ', i + 10)
    ais = re.findall(r"^ \{id:'([a-z0-9-]+)',name:'([^']+)'", s[i:j], re.M)
    return [(a, n) for a, n in ais if a not in SKIP]

def lerp(a, b, t): return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))

def grad_img(w, h, c1, c2, c3):
    g = Image.new('RGB', (w, h))
    px = g.load()
    for x in range(w):
        t = x / max(1, w - 1)
        c = lerp(c1, c2, t / .5) if t < .5 else lerp(c2, c3, (t - .5) / .5)
        for y in range(h): px[x, y] = c
    return g

def make_png(aid, name, out):
    S = 2; W, H = 1200 * S, 630 * S
    P1, P2, P3 = (165, 77, 255), (106, 77, 255), (59, 91, 253)
    bg = Image.new('RGB', (W, H), (247, 245, 255))
    # ラベンダーの光
    glow = Image.new('RGB', (W, H), (247, 245, 255))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W * .55, -H * .35, W * 1.15, H * .75), fill=(214, 200, 255))
    gd.ellipse((W * .75, H * .35, W * 1.2, H * 1.2), fill=(196, 214, 255))
    gd.ellipse((-W * .15, H * .7, W * .25, H * 1.3), fill=(230, 220, 255))
    bg = glow.filter(ImageFilter.GaussianBlur(70 * S))
    d = ImageDraw.Draw(bg)
    # 発光するリング（オリジナルの図形）
    ring = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rg = grad_img(W, H, P1, P2, P3).convert('RGBA')
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    cx, cy = int(W * .86), int(H * .5)
    for r, wd, a in ((250, 14, 255), (190, 8, 170), (320, 5, 110)):
        md.ellipse((cx - r * S, cy - r * S, cx + r * S, cy + r * S), outline=a, width=wd * S)
    rg.putalpha(mask)
    halo = rg.filter(ImageFilter.GaussianBlur(12 * S))
    bg = bg.convert('RGBA'); bg.alpha_composite(halo); bg.alpha_composite(rg)
    bg = bg.convert('RGB'); d = ImageDraw.Draw(bg)
    # 白いカード
    cl, ct, cr, cb = 56 * S, 56 * S, 1144 * S, 574 * S
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((cl, ct + 10 * S, cr, cb + 10 * S), 36 * S, fill=(90, 60, 255, 60))
    sh = sh.filter(ImageFilter.GaussianBlur(22 * S))
    bg = bg.convert('RGBA'); bg.alpha_composite(sh); bg = bg.convert('RGB'); d = ImageDraw.Draw(bg)
    card = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((cl, ct, cr, cb), 36 * S, fill=(255, 255, 255, 238), outline=(231, 226, 247, 255), width=2 * S)
    bg = bg.convert('RGBA'); bg.alpha_composite(card); bg = bg.convert('RGB'); d = ImageDraw.Draw(bg)
    # 上のラベル
    pill = font('Bold', 28 * S)
    t = 'AI診断'
    tw = d.textlength(t, font=pill)
    px0, py0 = 110 * S, 100 * S
    d.rounded_rectangle((px0, py0, px0 + tw + 44 * S, py0 + 52 * S), 26 * S, fill=(124, 77, 255))
    d.text((px0 + 22 * S, py0 + 26 * S), t, font=pill, fill='white', anchor='lm')
    # 「私に最適なAIは」
    d.text((110 * S, 215 * S), '私に最適なAIは', font=font('Bold', 62 * S), fill=(22, 19, 43), anchor='ls')
    d.text((112 * S, 262 * S), 'My best-fit AI is', font=font('Bold', 30 * S), fill=(93, 88, 120), anchor='ls')
    # AI名（グラデーション文字。幅に収まるよう縮める）
    size = 190
    maxw = 760 * S
    while True:
        f = font('Black', size * S)
        bw = d.textlength(name, font=f)
        if bw <= maxw or size <= 60: break
        size -= 6
    tm = Image.new('L', (W, H), 0)
    ImageDraw.Draw(tm).text((108 * S, 470 * S), name, font=f, fill=255, anchor='ls')
    gimg = grad_img(W, H, (130, 56, 224), (90, 72, 240), (59, 91, 253))
    bg.paste(gimg, (0, 0), tm)
    d = ImageDraw.Draw(bg)
    # 下段
    d.line((110 * S, 506 * S, 1090 * S, 506 * S), fill=(231, 226, 247), width=2 * S)
    d.text((110 * S, 542 * S), 'AI比較ナビ', font=font('Black', 34 * S), fill=(61, 42, 138), anchor='lm')
    d.text((1090 * S, 542 * S), 'aicomparenavi.com/diagnose', font=font('Bold', 28 * S), fill=(93, 88, 120), anchor='rm')
    bg = bg.resize((1200, 630), Image.LANCZOS)
    bg.save(out, 'PNG', optimize=True)

PAGE = '''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<!-- Google tag (gtag.js) Google Analytics 4：G-1R76RS4G75（GA4プロパティ「AI比較ナビ」） -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-1R76RS4G75"></script>
<script>
window.dataLayer=window.dataLayer||[];
function gtag(){{dataLayer.push(arguments);}}
gtag('js',new Date());
gtag('config','G-1R76RS4G75');
</script>
<title>診断したら私に最適なAIは{name}でした｜AI比較ナビ</title>
<meta name="description" content="AI診断の結果、私に最適なAIは{name}でした。6つの質問に答えるだけで、あなたに合うAIとプランが分かります。無料・ブラウザ内で完結。">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{site}/diagnose">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AI比較ナビ">
<meta property="og:locale" content="ja_JP">
<meta property="og:title" content="診断したら、私に最適なAIは{name}でした！">
<meta property="og:description" content="AI比較ナビの無料AI診断。6つの質問に答えるだけで、あなたに最適なAIとプランが分かります。">
<meta property="og:url" content="{site}/diagnose/r/{aid}">
<meta property="og:image" content="{site}/og/{aid}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="私に最適なAIは{name}（AI比較ナビのAI診断）">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="診断したら、私に最適なAIは{name}でした！">
<meta name="twitter:description" content="AI比較ナビの無料AI診断。6つの質問に答えるだけで、あなたに最適なAIとプランが分かります。">
<meta name="twitter:image" content="{site}/og/{aid}.png">
<style>
:root{{--ink:#16132b;--mute:#5d5878;--line:#e7e2f7;--pu:#6a40e8;--grad2:linear-gradient(90deg,#8438e0,#5a48f0 50%,#3b5bfd)}}
*{{box-sizing:border-box}}
body{{margin:0;min-height:100vh;display:grid;place-items:center;padding:20px;background:#f7f5ff;color:var(--ink);font:16px/1.7 "Noto Sans JP","Noto Sans SC","Noto Sans KR",system-ui,sans-serif}}
main{{width:min(640px,100%);text-align:center}}
img{{width:100%;height:auto;border-radius:18px;border:1px solid var(--line);box-shadow:0 18px 40px -22px rgba(90,60,255,.6);background:#fff}}
h1{{font-size:clamp(20px,5vw,26px);line-height:1.4;margin:18px 0 6px}}
p{{margin:0 0 18px;color:var(--mute)}}
.go{{display:block;min-height:64px;line-height:64px;border-radius:999px;background:var(--grad2);color:#fff;font-weight:800;font-size:clamp(20px,5vw,24px);text-decoration:none;box-shadow:0 14px 28px -14px rgba(90,60,255,.8)}}
.go:focus-visible{{outline:3px solid #b9a4ff;outline-offset:3px}}
small{{display:block;margin-top:14px}}small a{{color:var(--pu)}}
</style>
</head>
<body>
<main>
<img src="/og/{aid}.png" width="1200" height="630" alt="私に最適なAIは{name}（AI比較ナビのAI診断）">
<h1 id="t">診断したら、私に最適なAIは{name}でした！</h1>
<p id="d">6つの質問に答えるだけで、あなたに最適なAIとプランが分かります。無料・ブラウザ内で完結します。</p>
<a class="go" id="b" href="/diagnose">あなたも診断する</a>
<small><a href="/" id="h">AI比較ナビ（トップへ）</a></small>
</main>
<script>
(function(){{
var N={name_js};
var T={{
 ja:['診断したら、私に最適なAIは'+N+'でした！','6つの質問に答えるだけで、あなたに最適なAIとプランが分かります。無料・ブラウザ内で完結します。','あなたも診断する','AI比較ナビ（トップへ）'],
 en:['I took the quiz and my best-fit AI is '+N+'!','Answer six questions to find the AI and plan that fit you. Free, and it runs in your browser.','Take the quiz too','AI Compare Navi (home)'],
 zh:['诊断结果：最适合我的AI是'+N+'！','回答6个问题，就能知道最适合你的AI和方案。免费，在浏览器内完成。','你也来诊断','AI比较导航（首页）'],
 ko:['진단 결과, 나에게 맞는 AI는 '+N+'였어요!','6가지 질문에 답하면 나에게 맞는 AI와 요금제를 알 수 있어요. 무료이며 브라우저에서 이루어집니다.','나도 진단하기','AI 비교 내비(홈)']
}};
var l='ja';
try{{l=JSON.parse(localStorage.getItem('ai-lang'))||''}}catch(e){{l=''}}
if(!T[l]){{var n=(navigator.language||'ja').slice(0,2);l=T[n]?n:'ja'}}
document.documentElement.lang=l;
var a=T[l];['t','d','b','h'].forEach(function(id,i){{document.getElementById(id).textContent=a[i]}});
document.title=a[0]+' | AI比較ナビ';
}})();
</script>
</body>
</html>
'''

def main():
    ais = load_ais()
    if not ais: sys.exit('AISを読めませんでした')
    os.makedirs(os.path.join(PUB, 'og'), exist_ok=True)
    os.makedirs(os.path.join(PUB, 'diagnose', 'r'), exist_ok=True)
    for aid, name in ais:
        make_png(aid, name, os.path.join(PUB, 'og', aid + '.png'))
        import json
        html = PAGE.format(name=name, aid=aid, site=SITE, name_js=json.dumps(name))
        open(os.path.join(PUB, 'diagnose', 'r', aid + '.html'), 'w', encoding='utf8').write(html)
        print('ok', aid, name)

if __name__ == '__main__':
    main()
