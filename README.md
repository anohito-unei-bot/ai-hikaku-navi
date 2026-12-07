# AI比較ナビ

https://ai-hikaku-navi.ai-hikaku.workers.dev/

ChatGPT・Claude・Claude Duet・Grok・Grok Bot・DeepSeek・Gemini・Muse のアップデート履歴、料金比較、AIニュースをまとめたサイト（日本語・English・中文・한국어）。

## 公開のしくみ
GitHub に push すると Cloudflare Workers が自動で公開します（`wrangler.jsonc` で `public/` を配信）。
画面のURL（`/pricing`、`/ai/chatgpt` など）は、`public/` に `index.html` へのシンボリックリンク（例：`pricing.html`、`ai/chatgpt.html`）を置いて配信します。新しいAIを正式掲載するときは、`public/ai/（id）.html` → `../index.html` のリンクも追加してください。

## 更新のしかた
`public/index.html` の `<script>` 内のデータを編集します。
- `UPDATES`：AIごとのアップデート（日付を書けば自動で新しい順に並ぶ）
- `NEWS`：ニュース
- `AIS`：各AIの料金プラン
- `RATE`：円換算レート（1ドル＝何円）

## 公式アイコン
`public/icons/` に `chatgpt.png` などを置くと、文字アイコンの代わりに表示されます。

## アクセス解析
Cloudflare Web Analytics で数えています。画面の切り替えは `/pricing`・`/news`・`/guide`・`/compare`・`/favorites`・`/ai/chatgpt` のようなパスとして記録されます。自分の端末では一度だけ
`https://aicomparenavi.com/?owner=on` を開くと、その端末のアクセスは数えなくなります（戻すときは `?owner=off`）。
