# およGO のウェブサイト

「およGO」シリーズのアプリの紹介ページ、プライバシーポリシー、利用規約、特定商取引法にもとづく表記、サポートを置く静的サイトです。

- 公開先: https://shigenori.github.io/oyogo/swim/
- `swim/` — 水泳のアプリ「およGO」（Oyo GO Swim）のページのもと
  - `content/<言語>/<ページ>.html` — 本文。直すのはここ
  - `site.json` — 運営者名、お問い合わせ先、施行日、共通の文言
  - `assets/` — スタイル、アイコン、画面の画像（アプリのサンプルデータから撮ったもの）、書体
  - `build.py` — 本文を共通のヘッダーとフッターで包み、`docs/swim/` に公開用の HTML を書き出す
  - `assets/analytics.js` — 紹介ページの計測（Google Analytics）。ヨーロッパの人には同意バーを出し、許可した人だけ計測する。測定IDは `site.json` の `analytics_id`
- `docs/` — 公開される中身（GitHub Pages が配信する）。手で直さず、`build.py` で作り直す

## 直したあと

```bash
python3 swim/build.py
```

## ライセンスと出どころ

- 書体 Inter: SIL Open Font License（`swim/assets/Inter-LICENSE.txt`）
- 紹介ページのアイコン: Google の Material Symbols（Apache License 2.0）
- 日本語と英語のページは、必ず同時に直します
