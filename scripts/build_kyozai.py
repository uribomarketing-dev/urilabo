#!/usr/bin/env python3
"""うりぼのスマホ相談室の教材（/smaho/soudan/kyozai/）を作り直す。

使い方：
  python3 scripts/build_kyozai.py <ZenMaruGothic-Medium.ttf> <ZenMaruGothic-Bold.ttf>

作るもの：
  smaho/soudan/kyozai/pdf/*.pdf      … A4の教材（1枚ずつ）と、教材ごとの解説の手引き（t01〜。支援者・先生用）
  smaho/soudan/kyozai/img/*.webp     … 一覧に出す見本の画像
  fonts/zenmarugothic-*-kyozai.woff2 … 一覧ページで使う文字だけを入れた書体
一覧ページ（smaho/soudan/kyozai/index.html）は手で直す。教材の文面はこのファイルの SHEETS に書く。
教材を足すとき・直すときは、SHEETS を直してこのスクリプトを動かし、一覧ページのカードも合わせる。
scripts/kyozai_design/<ファイル名>.pdf があれば、そのPDF（デザイン済み）をそのまま使う。
文面を直したときは、デザイン済みのPDFを消すか、作り直してもらう（古い文面のまま出てしまうため）。
解説ページ（smaho/soudan/kyozai/guide/index.html）も、GUIDES からこのスクリプトが作る。
要るもの：google-chrome、pdftoppm、Pillow、fontTools、brotli。
Zen Maru Gothic は SIL Open Font License 1.1。
"""
import re, sys, html, json, pathlib, subprocess, tempfile, shutil
from fontTools import subset
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'smaho/soudan/kyozai'
MED, BOLD = [pathlib.Path(p).resolve() for p in sys.argv[1:3]]
LOGO = (ROOT / 'smaho/soudan/logo.png').as_uri()
QR = (ROOT / 'smaho/soudan/line-qr.png').as_uri()


def r(kanji, yomi):
    return f'<ruby>{kanji}<rt>{yomi}</rt></ruby>'


CSS = f"""
@font-face{{font-family:Z;font-weight:500;src:url({MED.as_uri()})}}
@font-face{{font-family:Z;font-weight:700;src:url({BOLD.as_uri()})}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0}}
body{{font-family:Z;font-weight:500;color:#331700;font-size:12pt;line-height:1.7;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.sheet{{width:210mm;min-height:296mm;padding:12mm 15mm 10mm;display:flex;flex-direction:column}}
.head{{display:flex;align-items:center;justify-content:space-between;gap:6mm;border-bottom:1.2mm solid #fdd048;padding-bottom:3mm}}
.head img{{height:19mm;width:auto}}
.kind{{font-size:10pt;font-weight:700;border:0.5mm solid #331700;border-radius:1.5mm;padding:1mm 3.5mm;white-space:nowrap}}
h1{{font-size:25pt;line-height:1.35;margin:6mm 0 2mm;font-weight:700}}
.sub{{font-size:12.5pt;margin:0 0 4mm}}
h2{{font-size:14.5pt;margin:5mm 0 2mm;padding-left:3mm;border-left:2mm solid #fdd048;line-height:1.4;font-weight:700}}
p{{margin:0 0 2.5mm}}
ul,ol{{margin:0 0 2.5mm;padding-left:1.5em}}
li{{margin:1mm 0}}
b{{font-weight:700}}
rt{{font-size:.45em;font-weight:500}}
.body{{flex:1;min-height:0}}
.box{{background:#fff1cf;border-radius:2mm;padding:4mm 5mm;margin:0 0 3mm}}
.box p:last-child,.box ul:last-child{{margin-bottom:0}}
.line{{border:0.5mm solid #331700;border-radius:2mm;padding:3mm 5mm;margin:0 0 3mm}}
.line p{{margin:0}}
.big3{{display:grid;gap:5mm;margin:5mm 0}}
.big3 div{{display:grid;grid-template-columns:52mm 1fr;align-items:center;gap:6mm;border:0.8mm solid #331700;border-radius:3mm;padding:6mm 7mm;background:#fff}}
.big3 b{{font-size:40pt;line-height:1.2;background:#fdd048;border-radius:2mm;text-align:center;padding:3mm 0}}
.big3 span{{font-size:17pt;line-height:1.6}}
table{{width:100%;border-collapse:collapse;margin:0 0 3mm}}
th,td{{border:0.3mm solid #331700;padding:2mm 3mm;text-align:left;vertical-align:top;font-size:11.5pt;line-height:1.55}}
th{{background:#fff1cf;font-weight:700}}
.tel td:first-child{{font-size:24pt;font-weight:700;white-space:nowrap;width:62mm;line-height:1.3}}
.tel td{{font-size:14pt;vertical-align:middle;padding:3.5mm 4mm}}
.fill{{display:inline-block;border-bottom:0.4mm solid #331700;min-width:28mm;height:1.3em;vertical-align:bottom}}
.fill.l{{min-width:70mm}}
.rows td{{height:9.5mm}}
.write{{border:0.3mm solid #331700;border-radius:1.5mm;height:17mm;margin:0 0 3mm}}
.write.s{{height:11mm}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}
.large li{{font-size:14.5pt;margin:2mm 0}}
.large[style] li,.mid li{{font-size:12.5pt;margin:1.2mm 0}}
.foot{{display:flex;align-items:center;gap:5mm;border-top:0.4mm solid #331700;padding-top:3mm;margin-top:3mm}}
.foot img{{width:23mm;height:23mm}}
.foot p{{margin:0;font-size:9.5pt;line-height:1.6}}
.foot b{{font-size:11.5pt}}
.src{{font-size:9.5pt;margin:0}}
"""

FOOT = (f'<div class="foot"><img src="{QR}" alt=""><p><b>うりぼのスマホ相談室（LINE・無料）</b><br>'
        '障がいのある人のスマホの困りごとを、LINEで聞いています。本人、ご家族、支援者のどなたからでも送れます。<br>'
        '受付は毎日9:00〜17:00です。LINEのID：@839fvugi　urilabo.com/smaho/soudan/<br>'
        '運営：合同会社Uribo　この紙は、コピーして配ったり、貼ったりできます。</p></div>')

TEL = ('<table class="tel">'
       '<tr><td>110</td><td>おどされている、家に来ると言われているなど、身の危険があるとき（警察）</td></tr>'
       '<tr><td>#9110</td><td>詐欺かもしれない、被害にあったかもしれないとき（警察相談専用電話）</td></tr>'
       '<tr><td>188</td><td>契約、請求、解約のトラブル（消費者ホットライン。近くの消費生活センターにつながります）</td></tr>'
       '<tr><td>0120-279-338</td><td>気持ちがつらくて、消えたいと思うとき（よりそいホットライン。24時間、無料）</td></tr>'
       '</table>')

# (ファイル名, ダウンロード時の名前, 種類, 本文HTML)
SHEETS = [
('01-aikotoba', 'スマホ相談室_01_止まる調べる聞く', '貼る（本人向け）', f"""
<h1>スマホで{r('困','こま')}ったら<br>{r('止','と')}まる・{r('調','しら')}べる・{r('聞','き')}く</h1>
<div class="big3">
<div><b>{r('止','と')}まる</b><span>「{r('今','いま')}すぐ」と{r('急','いそ')}がされたら、<br>{r('押','お')}す{r('前','まえ')}に{r('止','と')}まります。</span></div>
<div><b>{r('調','しら')}べる</b><span>{r('本物','ほんもの')}かどうかを、<br>{r('公式','こうしき')}のページで{r('調','しら')}べます。</span></div>
<div><b>{r('聞','き')}く</b><span>{r('分','わ')}からなければ、<br>だれかに{r('画面','がめん')}を{r('見','み')}せて{r('聞','き')}きます。</span></div>
</div>
<div class="box"><p style="font-size:15pt">ここで{r('聞','き')}ける{r('人','ひと')}は　<span class="fill l"></span>　さんです。</p></div>
<p style="font-size:13.5pt">{r('聞','き')}く{r('人','ひと')}が{r('近','ちか')}くにいないときは、{r('下','した')}のLINEに{r('送','おく')}ってください。{r('画面','がめん')}の{r('写真','しゃしん')}だけでも{r('送','おく')}れます。</p>
"""),
('02-renrakusaki', 'スマホ相談室_02_困ったときの連絡先', '貼る（みんな向け）', f"""
<h1>スマホで困ったときの連絡先</h1>
<p class="sub">急ぐときは、だれかの返事を待たずに、先に電話してください。</p>
{TEL}
<div class="box"><p>カードの番号や口座の情報を入力してしまったときは、カード会社や銀行にもすぐ連絡してください。</p></div>
<h2>この場所で聞ける人</h2>
<table class="rows"><tr><th style="width:50%">名前</th><th>いる時間・連絡のしかた</th></tr><tr><td></td><td></td></tr><tr><td></td><td></td></tr></table>
<p>どこにかければよいか分からないときは、下のLINEに送ってください。一緒に考えます。</p>
"""),
('03-konna-gamen', 'スマホ相談室_03_こんな画面が出たら', '配る（本人向け）', f"""
<h1>こんな{r('画面','がめん')}や{r('言葉','ことば')}が{r('出','で')}たら<br>{r('押','お')}す{r('前','まえ')}に{r('見','み')}せてください</h1>
<h2>{r('画面','がめん')}に{r('出','で')}る{r('言葉','ことば')}</h2>
<ul class="large">
<li>「{r('当選','とうせん')}しました」「プレゼントが{r('当','あ')}たりました」</li>
<li>「{r('未納','みのう')}の{r('料金','りょうきん')}があります」「{r('今日','きょう')}までに{r('払','はら')}ってください」</li>
<li>「ウイルスが{r('見','み')}つかりました」「このアプリを{r('入','い')}れてください」</li>
<li>「{r('今','いま')}すぐ」「あと5{r('分','ふん')}」と{r('急','いそ')}がせる{r('言葉','ことば')}</li>
</ul>
<h2>{r('知','し')}り{r('合','あ')}った{r('人','ひと')}から{r('届','とど')}く{r('言葉','ことば')}</h2>
<ul class="large">
<li>「お{r('金','かね')}を{r('貸','か')}して」「{r('代','か')}わりに{r('払','はら')}って」</li>
<li>「ギフトカードを{r('買','か')}って、{r('番号','ばんごう')}を{r('送','おく')}って」</li>
<li>「{r('写真','しゃしん')}を{r('送','おく')}って」「だれにも{r('言','い')}わないで」</li>
</ul>
<div class="box"><p style="font-size:14pt"><b>{r('送','おく')}らないもの</b><br>{r('暗証番号','あんしょうばんごう')}、パスワード、カードの{r('番号','ばんごう')}、SMSで{r('届','とど')}く{r('数字','すうじ')}（{r('認証','にんしょう')}コード）</p></div>
<p style="font-size:13.5pt">{r('押','お')}してしまったあとでも{r('大丈夫','だいじょうぶ')}です。{r('早','はや')}く{r('見','み')}せてくれると、できることが{r('増','ふ')}えます。</p>
"""),
('04-kikikata', 'スマホ相談室_04_相談を受けたときの聞き方', '支援者・先生が使う', """
<h1>スマホの相談を受けたときの聞き方</h1>
<p class="sub">本人が画面を見せてくれたとき、最初の5分でやることをまとめました。</p>
<div style="font-size:11pt;line-height:1.55">
<h2 style="margin-top:2mm">順番</h2>
<ol>
<li><b>お礼を言う。</b>最初の一言は「見せてくれてありがとう」です。</li>
<li><b>止める。</b>これ以上は押さない、払わない、返信しない、と一緒に決めます。</li>
<li><b>残す。</b>画面を消さずに、写真（スクリーンショット）に残します。</li>
<li><b>聞く。</b>いつからか、いくらか、相手との連絡がいまも続いているか。聞くのはこの3つからです。</li>
<li><b>つなぐ。</b>次に連絡する先を、本人と一緒に決めます。</li>
</ol>
<h2>言い換える言葉</h2>
<table>
<tr><th style="width:42%">つい言ってしまう言葉</th><th>代わりに言う言葉</th></tr>
<tr><td>なんで押したの</td><td>どの画面で押したか、一緒に見てもいい？</td></tr>
<tr><td>だから言ったでしょ</td><td>言ってくれて助かった</td></tr>
<tr><td>もうスマホは禁止</td><td>次に同じ画面が出たらどうするか、決めておこう</td></tr>
<tr><td>大丈夫、取り戻せるよ</td><td>取り戻せるかは、まだ分からない。窓口に一緒に聞こう</td></tr>
</table>
<h2>相談室が大事にしていること</h2>
<div class="box"><ul>
<li>スマホを取り上げたり禁止したりする前に、どう使うかを本人と一緒に決めます。</li>
<li>設定を変えるときは、本人のいる所で、本人に説明してから変えます。</li>
<li>暗証番号、パスワード、カードの番号は聞きません。</li>
</ul></div>
<p>おどされている、消えたいと書いてあるなど急ぐときは、聞き取りを続ける前に、110や0120-279-338（よりそいホットライン）へつなぎます。</p>
</div>
"""),
('05-hanashiai', 'スマホ相談室_05_使い方を一緒に決めるシート', '本人と一緒に書く', """
<h1>スマホの使い方を一緒に決めるシート</h1>
<p class="sub">決めるのは本人です。一緒に書く人は、選べる案を出して、本人が選ぶのを待ちます。</p>
<div class="line"><p>名前　<span class="fill" style="min-width:48mm"></span>　決めた日　<span class="fill"></span>年<span class="fill" style="min-width:14mm"></span>月<span class="fill" style="min-width:14mm"></span>日</p></div>
<h2>決めること</h2>
<table>
<tr><th style="width:52%">こと</th><th>決めた内容</th></tr>
<tr><td>1か月に、ゲームやアプリに使うお金</td><td><span class="fill"></span>円まで</td></tr>
<tr><td>夜、スマホを置く時間</td><td><span class="fill"></span>時</td></tr>
<tr><td>困った画面が出たときに見せる人</td><td><span class="fill"></span>さん</td></tr>
<tr><td>新しい契約や、高い買い物をする前に話す人</td><td><span class="fill"></span>さん</td></tr>
<tr><td>毎月の請求を一緒に見る日</td><td>毎月<span class="fill" style="min-width:14mm"></span>日ごろ</td></tr>
</table>
<h2>ほかに決めたこと</h2>
<div class="write s"></div>
<h2>次に見直す日</h2>
<div class="line"><p><span class="fill"></span>年<span class="fill" style="min-width:14mm"></span>月<span class="fill" style="min-width:14mm"></span>日<br>うまくいかなかった所は、責めずに、決めた内容の方を直します。</p></div>
<div class="cols"><div class="line"><p>本人のサイン</p><div style="height:5mm"></div></div><div class="line"><p>一緒に決めた人のサイン</p><div style="height:5mm"></div></div></div>
"""),
('06-seikyu', 'スマホ相談室_06_月に1回請求を一緒に見る', '本人と一緒に使う', """
<h1>月に1回、<br>請求を一緒に見る5分</h1>
<p class="sub">携帯代の請求を、本人と一緒に見ます。見る前に、本人に「一緒に見てもいい？」と聞きます。</p>
<h2>見る所は4つ</h2>
<ol>
<li>先月より、金額が増えていないか。</li>
<li>知らないサービスの名前や、付けた覚えのないオプションがないか。</li>
<li>携帯代と一緒に払う買い物（キャリア決済）や、アプリの中の買い物がないか。</li>
<li>同じ金額が、毎月引かれていないか。</li>
</ol>
<div class="box"><p><b>気になる行があったら</b><br>請求の画面や紙を写真に残します。契約している会社の公式の窓口で、何の料金かを確かめます。分からないときは、消費者ホットライン188か、下のLINEに送ってください。</p></div>
<h2>見た記録</h2>
<table class="rows">
<tr><th style="width:16%">月</th><th style="width:20%">見た日</th><th style="width:22%">請求の金額</th><th>気になった行</th></tr>
<tr><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td></tr>
</table>
"""),
('07-15fun', 'スマホ相談室_07_15分でできる進め方', '支援者・先生が使う', """
<h1>15分でできる<br>「止まる・調べる・聞く」の時間</h1>
<p class="sub">授業、作業所の朝の会、グループホームの集まりで使える進め方です。</p>
<div style="font-size:11.3pt;line-height:1.6">
<h2 style="margin-top:2mm">用意するもの</h2>
<p>教材01（止まる・調べる・聞く）、教材02（困ったときの連絡先）、教材03（こんな画面が出たら）。03は人数分を印刷します。</p>
<h2>進め方</h2>
<table>
<tr><th style="width:18%">時間</th><th>やること</th></tr>
<tr><td>はじめの3分</td><td>教材03を配ります。「こういう画面を見たことがある人はいますか」と聞きます。手が上がらなくても進めます。</td></tr>
<tr><td>次の5分</td><td>画面の例を1つ選びます。「押す前に何をしますか」と聞き、出てきた答えを否定せずに板書します。</td></tr>
<tr><td>次の4分</td><td>教材01を見せて、合言葉を全員で声に出します。「聞く」の相手を決めて、教材01と02の名前の欄に書きます。</td></tr>
<tr><td>おわりの3分</td><td>「困った画面が出たら、だれに見せますか」と、ひとりずつ聞きます。教材01と02は、みんなが通る場所に貼ります。</td></tr>
</table>
<h2>進める人が気をつけること</h2>
<div class="box"><ul>
<li>こわい話で終わらせません。最後は「見せる人がいる」で終わります。</li>
<li>押してしまった経験を話してくれた人には、まずお礼を言います。</li>
<li>実際に届いた画面を見本に使うときは、名前や電話番号を隠します。</li>
<li>終わったあとに個別に話しに来る人がいます。その時間を空けておきます。</li>
</ul></div>
</div>
"""),
('08-kiroku', 'スマホ相談室_08_トラブルが起きたときのメモ', '支援者・先生が使う', """
<h1>トラブルが起きたときのメモ</h1>
<p class="sub">窓口に電話する前に、分かる所だけ書きます。空欄があってもかまいません。暗証番号やパスワードは書きません。</p>
<table>
<tr><th style="width:34%">気づいた日</th><td></td></tr>
<tr><th>何が起きたか</th><td style="height:15mm"></td></tr>
<tr><th>金額</th><td></td></tr>
<tr><th>相手（会社の名前、アプリの名前、アカウントの名前）</th><td style="height:10mm"></td></tr>
<tr><th>支払いの方法（カード、携帯代と一緒、コンビニ、ギフトカードなど）</th><td style="height:10mm"></td></tr>
<tr><th>相手との連絡は続いているか</th><td>続いている　・　止まっている　・　分からない</td></tr>
<tr><th>画面の写真を残したか</th><td>残した　・　まだ</td></tr>
<tr><th>もう連絡した先</th><td style="height:9mm"></td></tr>
</table>
<h2>電話で最初に伝える文</h2>
<div class="box"><p>「スマホのトラブルのことで相談したいです。本人と一緒に電話しています。（　　）日に気づいて、金額は（　　）円です。」</p></div>
<h2>連絡先</h2>
<p>身の危険は110、詐欺かもしれないときは#9110、契約や請求のトラブルは188です。どこにかけるか迷うときは、このメモの写真を下のLINEに送ってください。</p>
"""),
('10-watasanai', 'スマホ相談室_10_口座とスマホは渡さない', '配る（本人向け）', f"""
<h1 style="font-size:22pt;margin-top:4mm">おどされても、{r('口座','こうざ')}とスマホは<br>{r('渡','わた')}しません</h1>
<h2>こんなことが{r('起','お')}きています</h2>
<ul class="mid">
<li>{r('大人','おとな')}{r('向','む')}けの{r('動画','どうが')}を{r('見','み')}ていたら、「{r('登録','とうろく')}{r('完了','かんりょう')}」と{r('出','で')}て、お{r('金','かね')}を{r('払','はら')}えと{r('言','い')}われた。</li>
<li>SNSやサイトで{r('知','し')}り{r('合','あ')}った{r('人','ひと')}に、{r('写真','しゃしん')}を{r('送','おく')}ったり{r('会','あ')}ったりしたあとで、「お{r('金','かね')}を{r('払','はら')}え」「{r('家族','かぞく')}や{r('職場','しょくば')}に{r('言','い')}うぞ」とおどされた。</li>
</ul>
<h2>そのあとに{r('言','い')}われること</h2>
<div class="box"><ul class="large" style="font-size:12.5pt">
<li>「{r('払','はら')}えないなら、{r('銀行','ぎんこう')}の{r('口座','こうざ')}やキャッシュカードを{r('渡','わた')}せ」</li>
<li>「スマホを{r('契約','けいやく')}して{r('渡','わた')}せ」</li>
<li>「{r('荷物','にもつ')}やお{r('金','かね')}を{r('受','う')}け{r('取','と')}るだけの{r('仕事','しごと')}をしろ」</li>
</ul></div>
<h2>{r('渡','わた')}すとどうなるか</h2>
<ul class="large" style="font-size:12.5pt">
<li>{r('渡','わた')}した{r('口座','こうざ')}やスマホは、{r('詐欺','さぎ')}に{r('使','つか')}われることがあります。</li>
<li>{r('渡','わた')}すと、{r('法律','ほうりつ')}に{r('違反','いはん')}することがあります。もう{r('渡','わた')}したときも、すぐに{r('相談','そうだん')}してください。</li>
<li>{r('自分','じぶん')}の{r('口座','こうざ')}が{r('使','つか')}えなくなることがあります。</li>
</ul>
<h2>やること</h2>
<p style="font-size:12.5pt">{r('払','はら')}いません。{r('渡','わた')}しません。{r('相手','あいて')}に{r('連絡','れんらく')}しません。<br>{r('恥','は')}ずかしいことでも、{r('見','み')}せる{r('人','ひと')}に{r('話','はな')}してください。{r('怒','おこ')}りません。<br>もう{r('渡','わた')}したときは、{r('銀行','ぎんこう')}・{r('携帯電話会社','けいたいでんわがいしゃ')}・{r('警察','けいさつ')}（#9110）に{r('相談','そうだん')}します。{r('身','み')}の{r('危険','きけん')}があるときは110。</p>
"""),
('09-chui-202701', 'スマホ相談室_09_今月の注意_2027年1月', '貼る（今月の注意）', f"""
<h1>{r('警察庁','けいさつちょう')}を{r('名乗','なの')}るSMSに<br>{r('注意','ちゅうい')}してください</h1>
<p class="sub">2027年1月の{r('注意','ちゅうい')}です。</p>
<h2>こういうSMSが{r('届','とど')}いています</h2>
<ul class="large">
<li>{r('送','おく')}った{r('人','ひと')}の{r('名前','なまえ')}が「NPA」と{r('出','で')}ます。</li>
<li>「{r('詐欺','さぎ')}が{r('増','ふ')}えています。{r('対策','たいさく')}のアプリを{r('入','い')}れてください」と{r('書','か')}いてあります。</li>
<li>リンクを{r('押','お')}すと、{r('警察庁','けいさつちょう')}のページにそっくりな、にせのページが{r('開','ひら')}きます。</li>
</ul>
<h2>アプリを{r('入','い')}れるとどうなるか</h2>
<div class="box"><p style="font-size:14pt">スマホを、{r('離','はな')}れた{r('場所','ばしょ')}から{r('勝手','かって')}に{r('動','うご')}かされるおそれがあります。</p></div>
<h2>やること</h2>
<ul class="large">
<li>SMSのリンクは{r('押','お')}しません。</li>
<li>アプリは、App Store か Google Play から{r('入','い')}れます。</li>
<li>{r('届','とど')}いたら、{r('押','お')}す{r('前','まえ')}にだれかに{r('見','み')}せます。</li>
</ul>
<p style="font-size:13pt">{r('警察庁','けいさつちょう')}が、SMSでアプリを{r('入','い')}れるように{r('求','もと')}めることはありません。</p>
<p class="src">もとにした{r('情報','じょうほう')}：{r('警察庁','けいさつちょう')}の{r('注意','ちゅうい')}の{r('呼','よ')}びかけ（2026年11月）。2026年10月の{r('終','お')}わりごろから、{r('数百件','すうひゃっけん')}が{r('確認','かくにん')}されています。</p>
"""),
]

# 解説の手引き（支援者・先生用）。教材1枚につき1枚。背景の事件や数字は、出典で確かめたものだけを書く。
# (ファイル名, ダウンロード時の名前, 本文HTML)
GUIDES = [
('t01-aikotoba', 'スマホ相談室_01_手引き_止まる調べる聞く', """
<h1>教材01「止まる・調べる・聞く」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>だまされないための知識を増やすより先に、困った画面が出たときの動きを3つに決めておく、という教材です。手口は毎月変わりますが、この3つは変わりません。</p>
<h2>3つの言葉の理由</h2>
<p><b>止まる。</b>だます側は急がせます。国民生活センターに届いた架空請求のSMSには、「本日中に連絡が無い場合は法的手段に移行します」と書かれていました。急がせる言葉が出たら止まる、と教えるのはこのためです。</p>
<p><b>調べる。</b>SMSやメールに書いてある電話番号やリンクは、相手が用意したものです。2019年には、SMSの番号に電話した人が、にせの消費生活センターの番号を案内され、「支払う必要がある」と言われて30万円を払った事例が公表されています。調べるときは、自分で公式のページを開きます。</p>
<p><b>聞く。</b>消費者庁の調査（2018年公表）では、障がいのある人は、トラブルのときに家族や親族に相談する傾向がありました。聞ける相手を先に決めて、名前を紙に書いておくと、その相手が支援者や先生にも広がります。</p>
<h2>いまの被害の大きさ</h2>
<div class="box"><p>警察庁によると、2026年1月から11月までの特殊詐欺は40,530件、被害額は3,118.0億円です（暫定値）。障がいのある人だけの話ではなく、だれでもだまされる前提で話します。</p></div>
<h2>聞かれやすいこと</h2>
<table><tr><th style="width:38%">質問</th><th>答え方</th></tr>
<tr><td>公式のページは、どうやって見分けるのですか</td><td>届いたリンクは使わず、会社の名前を自分で検索するか、前から使っているアプリを開きます。迷ったら「聞く」に進みます。</td></tr>
<tr><td>聞く人がいないときは</td><td>教材02の番号か、相談室のLINEを使います。画面の写真だけでも送れます。</td></tr></table>
<p class="src">出典：国民生活センター「突然、身に覚えのないサイトから料金請求のSMSがきた！」（2021年）、同「“ニセ”消費生活センターを案内する新手の架空請求の手口にご注意！」（2019年）、消費者委員会資料「障がい者の消費行動と消費者トラブル」（2018年）、警察庁「令和8年11月末における特殊詐欺の認知・検挙状況等について（暫定値）」</p>
"""),
('t02-renrakusaki', 'スマホ相談室_02_手引き_困ったときの連絡先', """
<h1>教材02「困ったときの連絡先」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>困ったときにかける番号を、だます側から教わらない、ということです。貼ってある番号を自分でかけます。</p>
<h2>それぞれの番号</h2>
<table><tr><th style="width:24%">番号</th><th>どこにつながるか</th></tr>
<tr><td>110</td><td>警察です。おどされている、家に来ると言われたなど、身の危険があるときに使います。</td></tr>
<tr><td>#9110</td><td>警察相談専用電話です。警察庁の特殊詐欺のページでも、不安を感じたときの相談先として案内されています。</td></tr>
<tr><td>188</td><td>消費者ホットラインです。近くの消費生活センターなどにつながります。契約、請求、解約の相談ができます。</td></tr>
<tr><td>0120-279-338</td><td>よりそいホットラインです。24時間、無料です。お金のトラブルで追いつめられて、消えたい気持ちが出たときに伝えます。</td></tr></table>
<h2>背景にある事例</h2>
<div class="box"><p>「利用料金の支払いがない」というSMSに書かれた番号へ電話した人が、「国民生活センターに相談する」と伝えたところ、相手から別の番号を案内されました。そこは、にせの消費生活センターで、「支払う必要がある」と言われ、プリペイド型電子マネーで30万円を払ってしまいました。そのあと、さらに50万円を請求されています（国民生活センター、2019年公表）。</p></div>
<h2>事業所や学校で知っておきたいこと</h2>
<p>消費者庁の調査（2018年公表）では、188を知らない施設が多く、利用者の消費者トラブルに「対応したことがない」と答えた施設は89か所で、全体の91.8％でした。支援者が番号を知っているだけで、つなげる先が1つ増えます。</p>
<h2>聞かれやすいこと</h2>
<table><tr><th style="width:38%">質問</th><th>答え方</th></tr>
<tr><td>電話が苦手な人は</td><td>支援者が横にいて、一緒にかけます。教材08のメモを先に書くと、話すことがまとまります。</td></tr>
<tr><td>どの番号か分からないときは</td><td>相談室のLINEに送ってもらえれば、かける先を一緒に決めます。</td></tr></table>
<p class="src">出典：国民生活センター「“ニセ”消費生活センターを案内する新手の架空請求の手口にご注意！」（2019年）、消費者委員会資料「障がい者の消費行動と消費者トラブル」（2018年）、警察庁 特殊詐欺対策ページ</p>
"""),
('t03-konna-gamen', 'スマホ相談室_03_手引き_こんな画面が出たら', """
<h1>教材03「こんな画面や言葉が出たら」の手引き</h1>
<p class="sub">紙に並べた言葉は、実際に相談や被害が出ている手口から選んでいます。言葉ごとの背景です。</p>
<table><tr><th style="width:27%">紙の言葉</th><th>背景にあるトラブル</th></tr>
<tr><td>「未納の料金があります」「今日までに払ってください」</td><td>架空請求です。国民生活センターへの相談は、2024年度に16,566件ありました（2026年5月31日時点の集計）。届いた番号に連絡すると、やり取りの中でお金を請求されたり、個人情報を知られて同じようなSMSがさらに届いたりします。</td></tr>
<tr><td>「ウイルスが見つかりました」</td><td>サポート詐欺です。にせの警告画面の番号に電話させ、遠隔操作のソフトを入れさせて、サポート料金を払わせます。5万円分の電子マネーを買って番号を入力したあと、「入力間違いで無効になった」と言われて買い直しを重ね、約60万円を払った事例があります。</td></tr>
<tr><td>「ギフトカードを買って、番号を送って」</td><td>架空請求でもサポート詐欺でも、コンビニでプリペイド型の電子マネーを買わせ、番号を伝えさせる払わせ方が多く使われています。番号を伝えると、カードを渡したのと同じです。</td></tr>
<tr><td>「お金を貸して」「代わりに払って」</td><td>SNS型ロマンス詐欺が代表です。会わないままやり取りを重ね、恋愛感情や親近感を持たせてお金をだまし取ります。警察庁によると、2026年1月から11月までに4,928件、被害額は429.4億円です（暫定値）。</td></tr>
<tr><td>「写真を送って」「だれにも言わないで」</td><td>性的な画像を使ったおどし（セクストーション）につながります。SNSで知り合った相手にビデオ通話で裸を見せるよう求められ、「フォロワーに送られたくなければ10万円払え」とおどされる手口です。警察は、一度払っても何度も要求されると注意しています。男性の被害も多くあります。</td></tr>
<tr><td>「当選しました」「今すぐ」「あと5分」</td><td>考える時間を取らせないための言葉です。手口が変わっても、急がせる所は共通しています。</td></tr></table>
<h2>配るときに気をつけること</h2>
<div class="box"><ul>
<li>「押した人が悪い」という話し方をしません。手口は、押したくなるように作られています。</li>
<li>写真の話は、全員の前では手口の説明までにします。心当たりのある人が、あとで個別に話せる時間を作ります。</li>
<li>送ってしまったあとでも、お金は払わず、画面を残して、110か#9110に相談します。</li>
</ul></div>
<p class="src">出典：国民生活センター「架空請求」相談件数（2026年5月31日現在）、同「突然、身に覚えのないサイトから料金請求のSMSがきた！」（2021年）、同 見守り新鮮情報 第473号（2024年）、同「パソコンで警告が出たらサポート詐欺に注意！」（2024年）、警察庁「令和8年11月末における特殊詐欺の認知・検挙状況等について（暫定値）」、北海道警察・栃木県警察のセクストーションの注意喚起</p>
"""),
('t04-kikikata', 'スマホ相談室_04_手引き_相談を受けたときの聞き方', """
<h1>教材04「相談を受けたときの聞き方」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>最初に見せてもらえるかどうかで、被害の大きさが変わります。聞き方の紙は、次も見せてもらうための紙です。</p>
<h2>早く見せてもらうと何が変わるか</h2>
<div class="box"><p>公表されている事例では、1回払ったあとに追加の請求が来ています。架空請求では30万円を払ったあとに50万円を請求され、サポート詐欺では5万円が約60万円になりました。性的な画像のおどしも、一度払っても何度も要求されます。1回目の前か、1回目の直後に見せてもらえれば、そこで止められます。</p></div>
<h2>5つの順番の理由</h2>
<table><tr><th style="width:22%">順番</th><th>理由</th></tr>
<tr><td>お礼を言う</td><td>責められると思うと、次は見せてもらえません。これは相談室の考えです。</td></tr>
<tr><td>止める</td><td>相手に連絡すると、やり取りの中でお金を請求されたり、個人情報を知られたりします（国民生活センター）。</td></tr>
<tr><td>残す</td><td>消費生活センターや警察に相談するとき、届いた文面や画面が手がかりになります。警察も、投稿を保存して相談するよう呼びかけています。</td></tr>
<tr><td>聞く</td><td>いつから、いくら、連絡が続いているか。この3つが分かれば、つなぐ先を決められます。</td></tr>
<tr><td>つなぐ</td><td>お金を払った、おどされているときは警察。契約や請求は188です。</td></tr></table>
<h2>「取り上げない」理由</h2>
<p>スマホを取り上げると、連絡も、相談も、困ったことを見せる手段も一緒になくなります。相談室は、使い方を本人と決め直すやり方をとっています。事業所として制限が必要だと考えるときは、本人の同意や計画への記載だけで決めず、必要な理由、ほかの方法、期間、見直す日を、サービス管理責任者と確かめてください。</p>
<h2>聞かれやすいこと</h2>
<table><tr><th style="width:38%">質問</th><th>答え方</th></tr>
<tr><td>本人が「大丈夫」と言って見せてくれません</td><td>無理に見ません。「困ったらこの紙の人に見せて」と教材01を渡し、月1回の請求を見る時間（教材06）で様子を見ます。</td></tr>
<tr><td>支援者が代わりに相手へ連絡してよいですか</td><td>相手には連絡しません。連絡するのは、公式の窓口と、188や警察です。</td></tr></table>
<p class="src">出典：国民生活センター「“ニセ”消費生活センターを案内する新手の架空請求の手口にご注意！」（2019年）、同 見守り新鮮情報 第473号（2024年）、同「突然、身に覚えのないサイトから料金請求のSMSがきた！」（2021年）、栃木県警察・北海道警察のセクストーションの注意喚起</p>
"""),
('t05-hanashiai', 'スマホ相談室_05_手引き_使い方を一緒に決めるシート', """
<h1>教材05「使い方を一緒に決めるシート」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>トラブルが起きる前に、お金と時間と「見せる人」を本人が決めておく紙です。支援者が決めた決まりを書く紙にはしません。</p>
<h2>背景にある課金のトラブル</h2>
<p>課金の仕組みは、子どもの相談でくわしく調べられています。大人でも仕組みは同じです。</p>
<div class="box"><ul>
<li>国民生活センターによると、小学生から高校生のオンラインゲームの相談は2022年度に4,024件あり、契約した金額の平均は約33万円でした。</li>
<li>携帯代と一緒に払う決済（キャリア決済）で、5か月の間に約5万円をゲームに使っていた事例があります。</li>
<li>端末にカードの番号が残っていて、そのまま課金に使われた事例があります。</li>
<li>消費生活センターは、本人にお金を使っているという認識がない場合がある、と注意しています。ゲームの中のポイントが増えただけだと思っていた、という相談もあります。</li>
</ul></div>
<h2>欄ごとの使い方</h2>
<table><tr><th style="width:34%">欄</th><th>話し合うときのポイント</th></tr>
<tr><td>1か月に使うお金</td><td>金額は本人が言った数字から始めます。多いと思っても、まず書きます。見直す日に、請求と比べます。</td></tr>
<tr><td>夜、スマホを置く時間</td><td>「何時に寝たいか」から聞きます。置く場所も一緒に決めると続きます。</td></tr>
<tr><td>見せる人、話す人</td><td>本人が選びます。支援者の名前でなくてもかまいません。</td></tr>
<tr><td>次に見直す日</td><td>守れなかった所は、本人を責めずに、決めた内容の方を直します。</td></tr></table>
<h2>設定を使うとき</h2>
<p>課金の上限や、買う前に確認を出す設定は、iPhoneにもAndroidにも、携帯会社にもあります。手順は変わるので、アップル、グーグル、携帯会社の公式ページで確かめてください。設定は、本人のいる所で、本人に説明してから入れます。</p>
<h2>聞かれやすいこと</h2>
<table><tr><th style="width:38%">質問</th><th>答え方</th></tr>
<tr><td>本人が「決めたくない」と言います</td><td>その日は書きません。「見せる人」の欄だけ書いて終わってもかまいません。</td></tr>
<tr><td>書いた紙は、だれが持ちますか</td><td>本人が持ちます。事業所で写しを持つときは、本人に聞いてからにします。</td></tr></table>
<p class="src">出典：国民生活センター「子どものオンラインゲーム 無断課金につながるあぶない場面に注意！！」（2024年）、山口県消費生活センター「消費生活トラブル情報 280号」（2024年）、鹿児島県消費生活センター 相談事例「オンラインゲームで高額課金」</p>
"""),
('t06-seikyu', 'スマホ相談室_06_手引き_月に1回請求を一緒に見る', """
<h1>教材06「月に1回、請求を一緒に見る5分」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>課金や定期的な引き落としは、請求を見るまで気づきにくいトラブルです。月に1回見れば、気づくのが早くなります。請求に出るのが遅れることもあるので、ふだんの声かけと合わせて使います。</p>
<h2>背景にある事例</h2>
<div class="box"><ul>
<li>キャリア決済で、5か月の間に約5万円をゲームに使っていた（国民生活センター、2024年公表）。</li>
<li>キャリア決済の引き落としが50万円になっていて、調べるとオンラインゲームの課金だった（京都府の資料にある高校生の事例）。</li>
<li>カード会社から「引き落としができなかった」と連絡が来て、総額約55万円の課金が分かった（山口県消費生活センター、2024年）。</li>
</ul></div>
<p>どれも、気づいたきっかけは請求か引き落としでした。</p>
<h2>4つの見る所の意味</h2>
<table><tr><th style="width:36%">見る所</th><th>分かること</th></tr>
<tr><td>先月より増えていないか</td><td>課金や新しい契約が始まったことに気づけます。</td></tr>
<tr><td>知らないサービス名やオプション</td><td>店頭やネットで、気づかないまま付いた契約が見つかります。</td></tr>
<tr><td>キャリア決済、アプリの中の買い物</td><td>ゲームやアプリでの買い物は、携帯代と一緒に請求されることがあります。</td></tr>
<tr><td>毎月同じ金額</td><td>定期的に引き落とされるサービスが見つかります。使っていなければ、解約を本人と相談します。</td></tr></table>
<h2>見るときに守ること</h2>
<p>請求は本人のものです。見る前に「一緒に見てもいい？」と聞き、断られた月は見ません。見て分かったことを、本人のいない所でほかの人に話しません。事業所で続けて行うときは、個別支援計画に書くかどうかを、サービス管理責任者と確かめてください。</p>
<h2>聞かれやすいこと</h2>
<table><tr><th style="width:38%">質問</th><th>答え方</th></tr>
<tr><td>請求は、どこで見られますか</td><td>携帯会社のアプリか、会員ページで見られます。紙の請求書が届く人は、それを使います。</td></tr>
<tr><td>知らない行を見つけたら</td><td>消さずに写真に残します。契約している会社の公式の窓口で、何の料金かを確かめます。分からないときは188か、相談室のLINEに送ってください。</td></tr></table>
<p class="src">出典：国民生活センター「子どものオンラインゲーム 無断課金につながるあぶない場面に注意！！」（2024年）、京都府「高校生の消費生活相談」資料、山口県消費生活センター「消費生活トラブル情報 280号」（2024年）</p>
"""),
('t07-15fun', 'スマホ相談室_07_手引き_15分でできる進め方', """
<h1>教材07「15分でできる進め方」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>進める人が、手口の専門家である必要はありません。聞かれて答えられないことは「一緒に調べよう」と言えば、合言葉の実演になります。</p>
<h2>話の種になる実際の事例</h2>
<p>教材03の例から1つ選ぶとき、次の事例を短く話せます。どれも公表されているものです。</p>
<table><tr><th style="width:24%">画面の例</th><th>話せる事例</th></tr>
<tr><td>未納の料金</td><td>SMSの番号に電話したら30万円を払うことになり、そのあと50万円を請求された。</td></tr>
<tr><td>ウイルスの警告</td><td>警告の番号に電話して、電子マネーを何度も買わされ、約60万円を払った。</td></tr>
<tr><td>警察庁を名乗るSMS</td><td>2026年10月の終わりごろから、数百件が確認された。教材09を使います。</td></tr></table>
<h2>出てきやすい発言と返し方</h2>
<table><tr><th style="width:38%">発言</th><th>返し方</th></tr>
<tr><td>「自分は引っかからない」</td><td>否定しません。「引っかからない人が、押す前にやっていることは何だろう」と聞いて、合言葉につなげます。</td></tr>
<tr><td>「前に押したことがある」</td><td>まずお礼を言います。くわしい話は、終わったあとに個別に聞きます。</td></tr>
<tr><td>「スマホを使うのがこわくなった」</td><td>こわがらせる時間にしません。「見せる人がいれば大丈夫」と伝えて、名前を書く作業に進みます。</td></tr>
<tr><td>「この画面は本物ですか」と自分のスマホを見せる</td><td>その場で判断しません。「あとで一緒に見よう」と伝え、終わってから教材04の順番で聞きます。</td></tr></table>
<h2>進める前に読んでおくもの</h2>
<div class="box"><p>教材01、02、03の手引きを先に読むと、言葉の理由と、番号のつながる先を説明できます。時間が5分しかない日は、教材01を見せて、聞ける人の名前を書く所だけを行います。</p></div>
<h2>終わったあと</h2>
<p>個別に話しに来た人がいたら、教材04の順番で聞きます。お金を払っていた、おどされている、という話が出たら、その日のうちに警察か188につなぎ、事業所や学校の決まりに沿って上の人に伝えます。</p>
<p class="src">出典：国民生活センター「“ニセ”消費生活センターを案内する新手の架空請求の手口にご注意！」（2019年）、同 見守り新鮮情報 第473号（2024年）、警察庁の注意の呼びかけ（2026年11月）</p>
"""),
('t08-kiroku', 'スマホ相談室_08_手引き_トラブルが起きたときのメモ', """
<h1>教材08「トラブルが起きたときのメモ」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>窓口に電話すると、何が、いつ、いくら、と聞かれます。先に書いておくと、電話が苦手な人でも話せます。</p>
<h2>欄ごとの意味</h2>
<table><tr><th style="width:30%">欄</th><th>なぜ書くか</th></tr>
<tr><td>気づいた日、何が起きたか</td><td>相談の出発点です。分かる範囲でかまいません。</td></tr>
<tr><td>金額</td><td>本人が言った金額か、請求に書いてある金額を書きます。推測では書きません。</td></tr>
<tr><td>相手</td><td>会社の名前、アプリの名前、アカウントの名前です。画面に出ているとおりに写します。</td></tr>
<tr><td>支払いの方法</td><td>方法によって、連絡する先が増えます。カードの番号や口座の情報を入力したときは、カード会社や銀行にもすぐ連絡します。</td></tr>
<tr><td>連絡が続いているか</td><td>続いているときは、まず返信を止めます。おどしが続くときは警察です。</td></tr>
<tr><td>画面の写真</td><td>届いた文面や画面が、相談の手がかりになります。消す前に残します。</td></tr></table>
<h2>背景にある事例</h2>
<div class="box"><p>国民生活センターは、身に覚えのない請求が来たとき、相手には連絡せず、判断できないときは188に相談するよう案内しています。相手に連絡すると、新たに個人情報を知られ、そのあとも同じようなSMSやメールが届く可能性があるためです。メモに書くのは、相手に伝えるためのものではなく、窓口に伝えるためのものです。</p></div>
<h2>書かないもの</h2>
<p>暗証番号、パスワード、カードの番号、SMSで届く認証コードは書きません。メモの写真を相談室に送るときも、写っていないか確かめます。</p>
<h2>聞かれやすいこと</h2>
<table><tr><th style="width:38%">質問</th><th>答え方</th></tr>
<tr><td>本人ではなく、支援者が電話してもよいですか</td><td>本人と一緒に電話するのが基本です。支援者だけで相談できるかは、窓口に最初に聞いてください。</td></tr>
<tr><td>お金は戻りますか</td><td>分かりません、と正直に伝えます。戻るかどうかは、払い方と相手によって変わるので、窓口に聞きます。</td></tr>
<tr><td>メモは、どこに置きますか</td><td>本人のものです。事業所で写しを持つときは、本人に聞いてからにします。</td></tr></table>
<p class="src">出典：国民生活センター「突然、身に覚えのないサイトから料金請求のSMSがきた！」（2021年）、同「覚えのない未納料金を請求する詐欺に注意！」（2024年）</p>
"""),
('t10-watasanai', 'スマホ相談室_10_手引き_口座とスマホは渡さない', """
<div style="font-size:9pt;line-height:1.45"><h1 style="font-size:17pt">教材10「口座とスマホは渡さない」の手引き</h1>
<h2>この紙で伝えること</h2>
<p>被害にあった人が、おどされたり頼まれたりして、口座やスマホを渡してしまうことがあります。渡すと、その人が詐欺に加わった側として扱われることがあります。被害の話と、加害の話を、1枚でつなげた教材です。</p>
<h2>入り口になるトラブル</h2>
<div class="box"><ul>
<li><b>ワンクリック請求。</b>無料のアダルト動画を見ていたら「登録完了」と出て、「誤作動の人はこちら」の番号に電話したところ、約50万円が発生していると言われた。30万円を電子マネーで払ったが、約束の返金はなかった（国民生活センター、2025年公表）。「支払わないと職場に連絡する」と迫られた相談もあります。</li>
<li><b>性的な画像や出会いを使ったおどし。</b>SNSで知り合った相手に画像を送ったあと、「知り合いや職場に送られたくなければ払え」とおどされます。一度払っても、何度も要求されます（警察の注意喚起）。</li>
<li><b>解決をうたう業者。</b>「無料相談」「返金可能」という窓口に相談したら探偵業者で、数万円を払ったが返金はなかった、という相談があります（国民生活センター、2016年公表）。</li>
</ul></div>
<p>性に関わる話は、人に言いにくいものです。だます側は、そこを利用して、だれにも相談させないようにします。</p>
<h2>被害から加害に変わる所</h2>
<table><tr><th style="width:30%">渡すもの</th><th>何が起きるか</th></tr>
<tr><td>口座、キャッシュカード</td><td>銀行は、口座を売る、貸す、譲ることを禁じています。渡した口座は特殊詐欺などの振込先に使われ、渡した人は犯罪収益移転防止法違反などで処罰の対象になることがあります。ほかの口座もすべて止められ、新しい口座を作れなくなるおそれがあります（大阪府警察、各銀行の案内）。</td></tr>
<tr><td>自分の名前で契約したスマホ</td><td>人に渡すつもりで契約して渡すと、携帯電話不正利用防止法などに触れることがあります。渡したスマホは、詐欺の電話に使われることがあります。</td></tr>
<tr><td>受け取るだけの仕事</td><td>お金や荷物を受け取る役は「受け子」と呼ばれ、逮捕されます。軽度の知的障がいのある20歳の女性が、受け子として逮捕され、有罪判決を受けた事例が報道されています（2022年）。</td></tr></table>
<p>銀行は、「簡単な仕事」「高額収入」といった誘いでキャッシュカードを送らせる手口に注意を呼びかけ、「犯罪とは思わなかった」は通用しないと書いています。おどしの支払いの代わりに求められる流れは、相談室が特に気をつけている点です。</p>
<h2>説明するときに気をつけること</h2>
<p>アダルトサイトを見たことや、知り合った人に会ったことを、責めたり禁止したりしません。伝えるのは「払わない、渡さない、話す」の3つです。全員の前では手口の説明までにして、個別に話せる時間を作ります。</p>
<h2>もう渡してしまったとき</h2>
<p>すぐに銀行や携帯電話会社に連絡して止め、警察（#9110か近くの警察署）に相談します。渡した本人を責めません。本人がこわがっているときは、支援者が一緒に行きます。責任がどうなるかは支援者が判断せず、警察や弁護士に聞いてください。</p>
<p class="src">出典：国民生活センター 見守り新鮮情報 第523号（2025年）、同「アダルトサイトの相談が5年連続1位に」（2016年）、同「『アダルトサイトとのトラブル解決』をうたう探偵業者にご注意！」（2016年）、大阪府警察「口座売買は犯罪です」、全国銀行協会・PayPay銀行・住信SBIネット銀行の案内、弁護士ドットコムニュース（2022年3月）、栃木県警察のセクストーションの注意喚起</p></div>
"""),
('t09-chui-202701', 'スマホ相談室_09_手引き_今月の注意_2027年1月', """
<h1>教材09「警察庁を名乗るSMS」の手引き</h1>
<p class="sub">2027年1月の「今月の注意」の背景です。</p>
<h2>何が起きているか</h2>
<div class="box"><ul>
<li>警察庁は2026年11月、警察庁が勧めている詐欺対策アプリのダウンロードページに似せた、にせのサイトが見つかったと発表しました。</li>
<li>送信元に「NPA」（警察庁の英語の略称）と出るSMSが届きます。「詐欺被害が多発しています。資金の安全を守るため、詐欺対策アプリをダウンロードしてください」という内容で、リンクが付いています。</li>
<li>2026年10月の終わりごろから、数百件が確認されています。</li>
<li>にせのサイトからファイルを入れると、スマホを遠隔操作されたり、中の情報を盗まれたりするおそれがあります。</li>
<li>アプリの提供元の会社の名前をかたるSMSも確認されています（長崎県警察）。</li>
</ul></div>
<h2>なぜ信じてしまうか</h2>
<p>詐欺に気をつけようとする気持ちを利用した手口です。本物の広報ポスターの画像が、にせのサイトに使われています。「警察からの知らせなら従う」と考える、まじめな人ほど押しやすい作りです。</p>
<h2>関係する被害</h2>
<p>警察官などを名乗ってお金をだまし取る「ニセ警察詐欺」は、警察庁によると、2026年1月から11月までに9,187件、被害額は1,096.5億円です（暫定値）。警察を名乗る連絡は、いま一番お金をとられている入り口の1つです。</p>
<h2>説明するときの言い方</h2>
<table><tr><th style="width:38%">伝えること</th><th>言い方の例</th></tr>
<tr><td>警察庁は、個人にSMSを送らない</td><td>「警察庁から、あなたのスマホにSMSが来ることはありません」</td></tr>
<tr><td>アプリは公式のストアから入れる</td><td>「アプリは、App Store か Google Play のマークを押して入れます。SMSのリンクからは入れません」</td></tr>
<tr><td>本物のアプリは実在する</td><td>「詐欺対策のアプリは本当にあります。入れたいときは、一緒に警察庁のページを開いて、そこから入れましょう」</td></tr></table>
<h2>入れてしまったかもしれないとき</h2>
<p>画面を残して、#9110か近くの警察署に相談します。インターネットバンキングを使っている人は、銀行にも連絡します。通信を止めたいときは、機内モードにしてWi-Fiも切ります。アプリを消す、初期化するなどの操作は、相談先の指示を聞いてから行います。</p>
<p class="src">出典：警察庁の発表を伝える報道（共同通信・読売新聞、2026年11月）、埼玉県警察「警察庁推奨アプリを装った偽サイト、偽SMSに注意」（2026年11月）、長崎県警察の注意喚起を伝える報道（長崎新聞、2026年12月14日）、警察庁「令和8年11月末における特殊詐欺の認知・検挙状況等について（暫定値）」</p>
"""),
]

GCSS = """
body{font-size:9.5pt;line-height:1.5}
.sheet{padding-top:10mm}
.head img{height:15mm}
.foot{padding-top:2mm;margin-top:2mm}
h1{font-size:18pt;margin:5mm 0 2mm}
.sub{font-size:10.5pt;margin:0 0 2mm}
h2{font-size:12pt;margin:3.5mm 0 1.5mm}
p{margin:0 0 2mm}
th,td{font-size:9.3pt;line-height:1.42;padding:1.1mm 2.5mm}
.box{padding:3mm 4mm;margin:0 0 2.5mm}
li{margin:.6mm 0}
.src{font-size:8pt;line-height:1.45;margin-top:2mm}
"""


GFOOT = ('<div class="foot"><p><b>うりぼのスマホ相談室（LINE・無料）</b>　LINEのID：@839fvugi　urilabo.com/smaho/soudan/kyozai/<br>'
         '運営：合同会社Uribo　この紙は、コピーして配ったり、研修で使ったりできます。</p></div>')


def page(kind, body, extra=''):
    return (f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}{extra}</style></head><body>'
            f'<div class="sheet"><div class="head"><img src="{LOGO}" alt="うりぼのスマホ相談室"><span class="kind">{kind}</span></div>'
            f'<div class="body">{body}</div>{GFOOT if extra else FOOT}</div></body></html>')


GUIDE_TITLES = {
 't01-aikotoba': ('01', '合言葉「止まる・調べる・聞く」', '01-aikotoba'),
 't02-renrakusaki': ('02', '困ったときの連絡先', '02-renrakusaki'),
 't03-konna-gamen': ('03', 'こんな画面や言葉が出たら', '03-konna-gamen'),
 't04-kikikata': ('04', 'スマホの相談を受けたときの聞き方', '04-kikikata'),
 't05-hanashiai': ('05', 'スマホの使い方を一緒に決めるシート', '05-hanashiai'),
 't06-seikyu': ('06', '月に1回、請求を一緒に見る5分', '06-seikyu'),
 't07-15fun': ('07', '15分でできる「止まる・調べる・聞く」の時間', '07-15fun'),
 't08-kiroku': ('08', 'トラブルが起きたときのメモ', '08-kiroku'),
 't10-watasanai': ('10', 'おどされても、口座とスマホは渡しません', '10-watasanai'),
}


def build_guide_page():
    """教材の解説ページ（guide/index.html）を、一覧ページの見た目と GUIDES の文面から作る。"""
    hub = (OUT / 'index.html').read_text(encoding='utf-8')
    gtag = re.search(r'<!-- Google tag \(gtag\.js\) -->.*?</script><script>.*?</script>', hub, re.S).group(0)
    style = re.search(r'<style>.*?</style>', hub, re.S).group(0)
    banner = re.search(r'<div class="inoya-banner".*?</div>', hub, re.S).group(0)
    line = 'https://line.me/R/ti/p/@839fvugi'
    url = 'https://urilabo.com/smaho/soudan/kyozai/guide/'
    title = 'スマホトラブル教材の解説（支援者・先生用）｜背景にある事件と説明のしかた'
    desc = ('うりぼのスマホ相談室の教材を使う支援者や先生のための解説です。教材1枚ごとに、背景にある実際のトラブルと件数、'
            '聞かれやすい質問と答え方、説明するときに気をつけることを、出典つきでまとめました。印刷できる手引き（PDF）もあります。')
    secs, toc = [], []
    for slug, _name, body in GUIDES:
        if slug.startswith('t09'):
            no, t, sheet = '09', '今月の注意（警察庁を名乗るSMS）', re.search(r"'(09-chui-\d+)'", open(__file__, encoding='utf-8').read()).group(1)
        else:
            no, t, sheet = GUIDE_TITLES[slug]
        b = re.sub(r'<h1[^>]*>.*?</h1>', '', body, flags=re.S)
        b, n = re.subn(r'<div style="[^"]*">', '', b)
        if n:  # 紙に収めるための外枠を外す
            k = b.rindex('</div>'); b = b[:k] + b[k + 6:]
        b = b.replace('<h2', '<h3').replace('</h2>', '</h3>').replace('class="box"', 'class="gbox"')
        b = re.sub(r' style="[^"]*"', '', b)
        b = b.replace('<table>', '<div class="tw"><table>').replace('</table>', '</table></div>')
        sid = 'k' + no
        toc.append(f'<li><a href="#{sid}">教材{no}　{t}</a></li>')
        secs.append(f'<section data-easy-hide id="{sid}"><h2>教材{no}　{t}</h2>{b}'
                    f'<p class="glinks"><a class="dl" href="../pdf/{sheet}.pdf">教材{no}のPDFを開く</a> '
                    f'<a class="dl sub" href="../pdf/{slug}.pdf">この手引きを印刷する（PDF）</a></p></section>')
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": url + "#page", "url": url, "headline": title, "description": desc, "inLanguage": "ja",
         "datePublished": "2027-01-01", "dateModified": "2027-01-01",
         "author": {"@id": "https://urilabo.com/about/#uribo-llc"}, "publisher": {"@id": "https://urilabo.com/about/#uribo-llc"},
         "isPartOf": {"@type": "WebSite", "@id": "https://urilabo.com/#website"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "うりぼラボ", "item": "https://urilabo.com/"},
            {"@type": "ListItem", "position": 2, "name": "スマホトラブル相談", "item": "https://urilabo.com/smaho/soudan/"},
            {"@type": "ListItem", "position": 3, "name": "支援者・先生のための教材", "item": "https://urilabo.com/smaho/soudan/kyozai/"},
            {"@type": "ListItem", "position": 4, "name": "教材の解説", "item": url}]}]}, ensure_ascii=False, separators=(',', ':'))
    easy = ('<template data-easy-sum><p class="ej-label">このページのかんたん版</p>'
            '<p class="ej-title" role="heading" aria-level="2"><ruby>教材<rt>きょうざい</rt></ruby>の<ruby>解説<rt>かいせつ</rt></ruby></p>'
            '<p>このページは、<ruby>支援者<rt>しえんしゃ</rt></ruby>や先生が読むページです。<br>教材の紙を、どう<ruby>説明<rt>せつめい</rt></ruby>すればよいかを書いています。<br>じっさいに起きたトラブルも書いています。</p>'
            '<p>スマホでこまっている人は、LINEで<ruby>相談<rt>そうだん</rt></ruby>できます。お金はかかりません。</p>'
            f'<div class="ej-btns"><a href="{line}" target="_blank" rel="noopener">LINEで相談する</a></div>'
            '<p class="ej-foot">くわしく読みたいときは、右下の「ふつうの文章にもどす」を押してください。</p></template>')
    html_ = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">{gtag}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="/images/favicon.png" type="image/png" sizes="64x64"><link rel="icon" href="/images/favicon-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="/images/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="うりぼラボ 公式サイト">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://urilabo.com/smaho/soudan/kyozai/ogp.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
{style}
<script src="/easy/easy-ja.js?v=20261219b" defer></script></head>
<body>
<a class="skip" href="#main">本文へ移動</a>
<header class="top"><div class="wrap"><a href="/" aria-label="うりぼラボ トップページへ"><img src="/images/logo_labo.png" width="700" height="379" alt="DX特化型・事業創出型 就労継続支援B型作業所 うりぼラボ"></a><a class="btn sm" href="{line}" target="_blank" rel="noopener">LINEで相談する</a></div></header>
<div class="band" data-easy-hide><div class="wrap">
<p class="crumb"><a href="/">うりぼラボ</a> › <a href="/smaho/soudan/">スマホトラブル相談</a> › <a href="/smaho/soudan/kyozai/">支援者・先生のための教材</a> › 教材の解説</p>
<p class="hero-logo"><picture><source srcset="/smaho/soudan/logo.webp" type="image/webp"><img src="/smaho/soudan/logo.png" width="720" height="360" alt="うりぼのスマホ相談室"></picture></p>
<p class="catch">教材の後ろにある、<br>実際のトラブルを知る</p>
<h1>スマホトラブル教材の解説（支援者・先生用）</h1>
<p class="lead">教材を配る人、貼る人、授業や集まりで話す人が、理由まで説明できるようにするためのページです。</p>
<p class="meta">公開日：2027年1月1日／更新日：2027年1月1日／運営：<a href="/about/">合同会社Uribo</a></p>
</div></div>
<main id="main" class="wrap">
{easy}
<div data-easy-hide class="answer"><b>ひとことで言うと</b><p>教材1枚ごとに、背景にある実際のトラブル、聞かれやすい質問と答え方、説明するときに気をつけることを書いています。事件や件数は、国民生活センター、警察庁、都道府県の警察と消費生活センターの発表、報道で確かめたものだけを載せ、出典を付けています。</p></div>
<details data-easy-hide class="toc" open><summary>このページの内容（目次）</summary><ol>{''.join(toc)}</ol></details>
<section data-easy-hide id="use"><h2>このページの使い方</h2>
<p>教材を使う前に、その教材の所だけ読めば足ります。全部を覚える必要はありません。聞かれて答えられないことは、「一緒に調べよう」と言ってください。</p>
<p>同じ内容を、教材ごとにA4で1枚の手引き（PDF）にしています。職員の研修や、授業の準備で配れます。</p>
<p>数字は、2027年1月1日に確かめたものです。新しい発表が出たら、毎週月曜の更新で直します。</p></section>
{''.join(secs)}
<div data-easy-hide class="cta"><picture><source srcset="/smaho/soudan/logo.webp" type="image/webp"><img class="cta-logo" src="/smaho/soudan/logo.png" width="720" height="360" alt="" loading="lazy" decoding="async"></picture><h2>説明に迷ったら、送ってください</h2>
<p>支援者や先生からの相談も、無料で受けています。</p>
<div class="row"><a class="btn line lg" href="{line}" target="_blank" rel="noopener">LINEで無料相談する</a></div>
<p class="meta">受付時間：毎日9:00〜17:00／相談は無料</p></div>
<section data-easy-hide><h2>あわせて読まれているページ</h2><div class="related"><a href="/smaho/soudan/kyozai/">支援者・先生のためのスマホトラブル教材<span>印刷して配れるA4の教材（無料）</span></a><a href="/smaho/soudan/">うりぼのスマホ相談室<span>障がいのある人のスマホトラブルを、LINEで無料で相談できる窓口</span></a></div></section>
</main>
<footer><div class="wrap">
<p>うりぼのスマホ相談室（障がいのある人のスマホトラブル相談）<br>運営：合同会社Uribo（代表社員 藤原寛）<br>〒899-4325 鹿児島県霧島市国分松木町18番27号206号</p>
<p><a href="/">うりぼラボ</a>／<a href="/smaho/soudan/">うりぼのスマホ相談室</a>／<a href="/smaho/soudan/kyozai/">支援者・先生のための教材</a>／<a href="/smaho/privacy.html">プライバシーポリシー</a>／<a href="/about/">基本情報</a>／<a href="/base/">うりぼベース玉里・うりぼベース清水（グループホーム）</a>／<a href="/uribo/">合同会社Uribo</a></p>
{banner}
</div></footer>
<nav class="dock" aria-label="教材を見る"><a href="/smaho/soudan/kyozai/#list">教材の一覧</a><a class="p" href="{line}" target="_blank" rel="noopener">LINEで相談する</a></nav>
</body>
</html>
"""
    (OUT / 'guide').mkdir(exist_ok=True)
    (OUT / 'guide/index.html').write_text(html_, encoding='utf-8')


def main():
    (OUT / 'pdf').mkdir(parents=True, exist_ok=True)
    (OUT / 'img').mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp())
    jobs = [(slug, kind, body, '') for slug, _n, kind, body in SHEETS]
    jobs += [(slug, '支援者・先生用　解説の手引き', body, GCSS) for slug, _n, body in GUIDES]
    bad = []
    for slug, kind, body, extra in jobs:
        src = tmp / f'{slug}.html'
        src.write_text(page(kind, body, extra), encoding='utf-8')
        pdf = OUT / 'pdf' / f'{slug}.pdf'
        designed = ROOT / 'scripts/kyozai_design' / f'{slug}.pdf'
        if designed.exists():
            shutil.copy(designed, pdf)
        else:
          subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                        '--virtual-time-budget=4000', f'--print-to-pdf={pdf}', src.as_uri()],
                       check=True, capture_output=True)
        if designed.exists():
            pass
        subprocess.run(['pdftoppm', '-r', '70', '-png', str(pdf), str(tmp / slug)], check=True)
        pages = sorted(tmp.glob(f'{slug}-*.png'))
        if len(pages) != 1:
            bad.append(slug); continue
        Image.open(pages[0]).convert('RGB').save(OUT / 'img' / f'{slug}.webp', quality=80, method=6)
        print(slug, pdf.stat().st_size)
    shutil.rmtree(tmp)
    if bad:
        sys.exit('中止：1枚に収まっていません → ' + '、'.join(bad))
    # 一覧ページ用の書体
    idx = OUT / 'index.html'
    if idx.exists():
        build_guide_page()
        both = idx.read_text(encoding='utf-8') + (OUT / 'guide/index.html').read_text(encoding='utf-8')
        text = html.unescape(re.sub(r'<style>.*?</style>', '', both, flags=re.S))
        chars = sorted(set(text) | set('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ、。・「」（）〜：／！？…ー→↓✓ 　'))
        chars = [c for c in chars if c >= ' ']
        for src, out in ((MED, 'zenmarugothic-500-kyozai.woff2'), (BOLD, 'zenmarugothic-700-kyozai.woff2')):
            opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.name_IDs = [1, 2]; opt.notdef_outline = True
            f = subset.load_font(str(src), opt)
            s = subset.Subsetter(opt); s.populate(text=''.join(chars)); s.subset(f)
            subset.save_font(f, str(ROOT / 'fonts' / out), opt)
            print(out, (ROOT / 'fonts' / out).stat().st_size, '文字数', len(chars))


if __name__ == '__main__':
    main()
