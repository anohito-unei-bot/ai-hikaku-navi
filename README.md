# AI比較ナビ

https://ai-hikaku-navi.ai-hikaku.workers.dev/

ChatGPT・Claude・Claude Duet・Grok・Grok Bot・DeepSeek・Gemini・Muse のアップデート履歴、料金比較、AIニュースをまとめたサイト（日本語・English・中文・한국어）。

## 公開のしくみ
GitHub に push すると Cloudflare Workers が自動で公開します（`wrangler.jsonc` で `public/` を配信）。
画面のURL（`/pricing`、`/ai/chatgpt` など）は、`public/` に `index.html` へのシンボリックリンク（例：`pricing.html`、`ai/chatgpt.html`）を置いて配信します。新しいAIを正式掲載するときは、`public/ai/（id）.html` → `../index.html` のリンクも追加してください。

## 更新のしかた
`public/index.html` の `<script>` 内のデータを編集します。
- `UPDATES`：AIごとのアップデート（日付を書けば自動で新しい順に並ぶ）。末尾は `予定なら1（通常は0）, 重要度1〜3`。重要度は省略すると1（★）。3＝新しい主力モデル・新サービス・大きな料金改定／2＝注目の機能追加・モデル更新・提供地域の拡大・終了予告／1＝小さな改善・ベータや地域限定・見た目の変更
- プラン `[名前, 価格, 説明, 円の公式価格, 年払いの月あたり価格]`：年額は月額×12で自動計算。年払いがあるプランだけ5番目に年払いの月額（例 `'$17'`）を書く
- SEO：ページごとの title / description / canonical / OGP / 構造化データは `SEOP` と `seo()` が画面切り替え時に書き換える。新しいAIページを増やしたら `public/sitemap.xml` にも追加する
- 広告：`public/ads.txt` とindex.htmlの`<head>`にGoogle AdSenseの自動広告コードがある（審査前は広告が出なくて正常）
- `NEWS`：ニュース
- `AIS`：各AIの料金プラン
- `RATE`：円換算レート（1ドル＝何円）

## 公式アイコン
`public/icons/` に `chatgpt.png` などを置くと、文字アイコンの代わりに表示されます。

## アクセス解析
Cloudflare Web Analytics で数えています。画面の切り替えは `/pricing`・`/news`・`/guide`・`/compare`・`/favorites`・`/ai/chatgpt` のようなパスとして記録されます。自分の端末では一度だけ
`https://aicomparenavi.com/?owner=on` を開くと、その端末のアクセスは数えなくなります（戻すときは `?owner=off`）。


## 機能ページ（比較表・診断・変更履歴・実力比較）
データ構造と毎日の更新手順は [docs/データ構造と更新手順.md](docs/データ構造と更新手順.md) を参照。
