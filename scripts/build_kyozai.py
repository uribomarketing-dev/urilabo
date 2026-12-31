#!/usr/bin/env python3
"""うりぼのスマホ相談室の教材（/smaho/soudan/kyozai/）を作り直す。

使い方：
  python3 scripts/build_kyozai.py <ZenMaruGothic-Medium.ttf> <ZenMaruGothic-Bold.ttf>

作るもの：
  smaho/soudan/kyozai/pdf/*.pdf      … A4の教材（1枚ずつ）
  smaho/soudan/kyozai/img/*.webp     … 一覧に出す見本の画像
  fonts/zenmarugothic-*-kyozai.woff2 … 一覧ページで使う文字だけを入れた書体
一覧ページ（smaho/soudan/kyozai/index.html）は手で直す。教材の文面はこのファイルの SHEETS に書く。
教材を足すとき・直すときは、SHEETS を直してこのスクリプトを動かし、一覧ページのカードも合わせる。
要るもの：google-chrome、pdftoppm、Pillow、fontTools、brotli。
Zen Maru Gothic は SIL Open Font License 1.1。
"""
import re, sys, html, pathlib, subprocess, tempfile, shutil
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
.sheet{{width:210mm;height:297mm;padding:12mm 15mm 10mm;display:flex;flex-direction:column;overflow:hidden}}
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
.rows td{{height:11.5mm}}
.write{{border:0.3mm solid #331700;border-radius:1.5mm;height:17mm;margin:0 0 3mm}}
.write.s{{height:11mm}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}
.large li{{font-size:14.5pt;margin:2mm 0}}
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
<h2>用意するもの</h2>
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
"""),
('08-kiroku', 'スマホ相談室_08_トラブルが起きたときのメモ', '支援者・先生が使う', """
<h1>トラブルが起きたときのメモ</h1>
<p class="sub">窓口に電話する前に、分かる所だけ書きます。空欄があってもかまいません。暗証番号やパスワードは書きません。</p>
<table>
<tr><th style="width:34%">気づいた日</th><td></td></tr>
<tr><th>何が起きたか</th><td style="height:20mm"></td></tr>
<tr><th>金額</th><td></td></tr>
<tr><th>相手（会社の名前、アプリの名前、アカウントの名前）</th><td style="height:14mm"></td></tr>
<tr><th>支払いの方法（カード、携帯代と一緒、コンビニ、ギフトカードなど）</th><td style="height:14mm"></td></tr>
<tr><th>相手との連絡は続いているか</th><td>続いている　・　止まっている　・　分からない</td></tr>
<tr><th>画面の写真を残したか</th><td>残した　・　まだ</td></tr>
<tr><th>もう連絡した先</th><td style="height:12mm"></td></tr>
</table>
<h2>電話で最初に伝える文</h2>
<div class="box"><p>「スマホのトラブルのことで相談したいです。本人と一緒に電話しています。（　　）日に気づいて、金額は（　　）円です。」</p></div>
<h2>連絡先</h2>
<p>身の危険は110、詐欺かもしれないときは#9110、契約や請求のトラブルは188です。どこにかけるか迷うときは、このメモの写真を下のLINEに送ってください。</p>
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


def page(kind, body):
    return (f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="sheet"><div class="head"><img src="{LOGO}" alt="うりぼのスマホ相談室"><span class="kind">{kind}</span></div>'
            f'<div class="body">{body}</div>{FOOT}</div></body></html>')


def main():
    (OUT / 'pdf').mkdir(parents=True, exist_ok=True)
    (OUT / 'img').mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp())
    for slug, _name, kind, body in SHEETS:
        src = tmp / f'{slug}.html'
        src.write_text(page(kind, body), encoding='utf-8')
        pdf = OUT / 'pdf' / f'{slug}.pdf'
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                        '--virtual-time-budget=4000', f'--print-to-pdf={pdf}', src.as_uri()],
                       check=True, capture_output=True)
        subprocess.run(['pdftoppm', '-r', '70', '-png', str(pdf), str(tmp / slug)], check=True)
        pages = sorted(tmp.glob(f'{slug}-*.png'))
        if len(pages) != 1:
            sys.exit(f'中止：{slug} が {len(pages)} ページになりました。1枚に収めてください。')
        Image.open(pages[0]).convert('RGB').save(OUT / 'img' / f'{slug}.webp', quality=80, method=6)
        print(slug, pdf.stat().st_size)
    shutil.rmtree(tmp)
    # 一覧ページ用の書体
    idx = OUT / 'index.html'
    if idx.exists():
        text = html.unescape(re.sub(r'<style>.*?</style>', '', idx.read_text(encoding='utf-8'), flags=re.S))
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
