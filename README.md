# urilabo

urilabo.com（うりぼラボ公式サイト）の正本です。運営は合同会社Uribo です。

## 中身

- index.html … うりぼラボ（DX特化型・事業創出型 就労継続支援B型作業所）のトップ
- base/ … うりぼベース玉里・うりぼベース清水（グループホーム）
- uribo/ … 合同会社Uribo の全体紹介
- smaho/ … スマホ見守りサービス「あのね」（新規の受付は一旦止めています）
- ivy/ ・ 1-44/ … IVY と 1-44 by Uribo labo
- hem/hearing/ … スマートフォン見守りサービスの月次ヒアリングの入力ページ（職員用。紙のシートのQRコードから開く。検索には出さず、sitemap.xml にも入れない。#k1〜#k12 でその回が開く。送り先は Formspree）
- hem/hoshu/ … 服薬管理ボックスの週1回の点検の報告ページ（利用者が○×で送る。紙の保守点検シートのQRコードから開く。検索には出さず、sitemap.xml にも入れない。送り先は Formspree）
- about/ ・ work/ ・ kengaku/ ・ kouchin/ ほか … 基本情報と案内のページ

## 反映のしかた

main に入った変更は、GitHub Actions（.github/workflows/deploy.yml）が ConoHa の公開フォルダへ自動でアップロードします。直すときは作業ブランチとプルリクエストで出し、確認してから main に入れます。

トップの「最新の動き」と「うりぼラボの歩み」は scripts/update_news.py が自動で書き換えます。手では直しません。

スマホのページは、入口（smaho/）から「相談する（smaho/soudan/）」「練習する（smaho/sim/）」「教える（smaho/soudan/kyozai/ と、その解説 guide/）」に分かれます。会社の紹介、「はじめに」、「あのね」の開発の話、事業所の一覧は「私たちについて（smaho/about/）」にまとめ、ほかのページには置きません。「あのね」の説明は smaho/anone/ にあります。どのページも、いちばん上に5つの部屋の並び（.rooms）を出します。1ページに見せる話は4つまでにし、それ以外は「もっと知りたいとき」の中にたたみます。

入口・相談する・教える・私たちについての4ページのレイアウトは、各ページの <head> のいちばん最後にある <style id="gpt-layout"> に入っています（2027-01-01、ChatGPT作。Claudeが文言の一致を確かめて組み込み）。2027-01-02 に、残りの5ページ（練習する・教材の解説・あのね・プライバシーポリシー・利用規約）にも <style id="gpt-layout"> を入れ、4ページ分も後から足した所まで含む版に差し替えました。教材の解説は scripts/build_kyozai.py が作るので、そのレイアウトは scripts/gpt_layout_guide.css に置いてあります（直すときは、このファイルとページの両方）。運営の表記は「HOUSE OF INOYA スマホ見守り委員会（合同会社Uribo）」、文章構成は「INOVISION」です。委員会のロゴは smaho/img/iinkai-yoko.png と iinkai-ichigyo.png、「うりぼの困ったスマホ」のロゴは smaho/sim/logo.webp、教材のロゴは smaho/soudan/kyozai/logo.webp です。見た目を直すときは、ここを直します。LINEのボタン（.dock、.cta、上の .btn）を隠す指定は外してあります。

スマホのページでは、次の3つが自動で変わります（「最新の動き」は smaho/about/、「今月の確かめごと」は smaho/ に出ます）。

- 「最新の動き」の1行 … scripts/update_news.py が、トップの帯と一緒に書き換えます。
- 「今月の確かめごと」… 12か月分の文面は scripts/season_data.py にあります。scripts/update_season.py が毎日、今月の分に印を付けます。文面を変えたときは `python3 scripts/update_season.py --rebuild` を動かし、書体（scripts/build_soudan_font.py。入口・相談する・私たちについての3ページ分）も作り直して、ページの書体の ?v=… を新しくします。
- 更新日 … 構造化データの dateModified と本文の「更新日」は、deploy のときに scripts/update_modified.py が、そのページを最後に直した日にそろえます。手では直しません。

「うりぼの困ったスマホ」（smaho/sim/、スマホトラブルの練習シミュレーター）は1つのファイルでできています。事例の文面は smaho/sim/index.html の中の CASES にあります。文面を変えたら `python3 scripts/build_sim_font.py <Medium> <Bold>` で書体を作り直し、ページの woff2 の ?v=… を新しくします。「やること」の文は、公的機関の案内で確かめた内容だけを書きます（もとにした情報は、事例ごとの src に書く）。smaho/sim/#c1〜#c10 で開くと、その番号の事例がすぐ始まります。教材の一覧（smaho/soudan/kyozai/）の各カードにある「この紙に合う練習」は、この番号でつないでいます。事例の順番を変えたら、カードのリンクと、ページの中の KZ（事例に合う紙）も合わせます。

## 事実（日付・番号・金額・時間）を変えたときに直すファイル

1. 該当ページのHTML（本文と、同じページの構造化データ）
2. llms.txt
3. llms-full.txt（python3 scripts/build_llms_full.py で作り直す）
4. sitemap.xml は deploy のときに自動で日付が入ります

## うりぼベースの空き状況の日付を変えるとき

`python3 scripts/update_vacancy.py 2026年12月2日 2026年12月11日` のように、今の日付と新しい日付を渡します。base/ のページと llms.txt・llms-full.txt の日付がまとめて変わります。

## うりぼベース玉里・うりぼベース清水の住所と電話の出し方

- 入居相談のページ（base/ の本文）には、番地と拠点別の電話を載せます。
- llms.txt・llms-full.txt と構造化データには、町名までと共通窓口（070-8482-5454）だけを載せます。scripts/build_llms_full.py は、番地や099番号が入っていると作り直しを止めます。

## 職員の端末を計測から外すとき

職員のスマホやパソコンで、一度だけ https://urilabo.com/?staff=1 を開きます。その端末からのアクセスは、Googleアナリティクスに記録されなくなります。戻すときは https://urilabo.com/?staff=0 を開きます。

## 関連

- HOUSE OF INOYA（グループ全体）: https://inoya.tokyo/
- 表記と数字の正本: inoya-tokyo リポジトリの data/facts.json

## わかりやすい日本語（かんたん版）

全ページの右下に「わかりやすい日本語」のボタンがあります（easy/easy-ja.js。1-44 も同じ）。押すと、そのページの要点だけを短い文で読めます。

- 要点は、各ページの `<template data-easy-sum>` の中に書きます。かんたん版では、このカードが出て、`data-easy-hide` を付けた本文は隠れます。
- トップと 404 は、文ごとに `data-easy="…"` で入れ替えています。
- 書き方：分かち書きはしない。短い文を1行ずつ。難しい言葉には読みがな（ruby）を付ける。事実（日付・金額・電話・住所）は本文と同じにする。
- easy/easy-ja.js を変えたときは、全ページの読み込み先の ?v=… も新しい値に変えます（ブラウザが1週間、古いファイルを使い続けるため）。
- 本文の事実を変えたときは、同じページのかんたん版も直します。空き状況の日付は scripts/update_vacancy.py がカードの中もまとめて変えます。
- ediblespoon/ は自動では反映されません（ediblespoon-sync の push を手で動かします）。別ドメインなので、共通スクリプトは https://urilabo.com/easy/easy-ja.js を読み込みます。

## 検索とAI向けの整え（2027年1月1日）

- スマホの7ページは、パンくず（構造化データ）をすべて「うりぼラボ › うりぼのスマホ相談室（/smaho/）› 各ページ」にそろえた。ページを足すときも同じ形にする。
- 入口（/smaho/）の h1 は説明の一文（障がいのある人のスマホの困りごとを…）。「今日は、どうしましたか？」は見た目だけ大きい p（class="q"）。
- /smaho/sim/ の事例一覧は、スクリプトを動かさない検索やAIにも読めるよう、HTMLにも同じ内容を書いてある（ul#caselist と、構造化データの hasPart）。CASES の題や副題を変えたら、この2か所も同じ文に直す。
- サイト共通の案内リンク「スマホ見守りサービス」は入口（/smaho/）へ。「あのね」と書いてあるリンクだけ /smaho/anone/ へ。
- llms.txt を直したら `python3 scripts/build_llms_full.py` で llms-full.txt を作り直す。
- /smaho/sim/ の「本物のこともあります」（裁判所の特別送達、携帯会社のSMS、カード会社の確認、認証番号、無料のあとの請求）は、法務省・国民生活センター・NTTドコモ・JCB・山口県の案内で確かめた内容だけを書いている。足すときも、公式の案内で確かめてから。
- /smaho/privacy.html は2部構成。前半が「うりぼのスマホ相談室（無料のLINE相談）での取り扱い」（2027年1月2日追加）、後半が「あのね」の条文（2025年3月20日制定）。相談室のやり方を変えたら前半を直す。
- /smaho/sim/ の終わりの画面は、事例ごとに合う教材へつなぐ（スクリプトの KZ。事例の順番を変えたら、ここも同じ順に直す）。
- 解説ページの出典のリンクと教材04の進め方は、ページと scripts/build_kyozai.py の両方を直してある（手引きのPDFは作り直していない）。
