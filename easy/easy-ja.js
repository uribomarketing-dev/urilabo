/* わかりやすい日本語（かんたん版） 切り替えボタン（全ページ共通）
   書き方は2つある。
   1) 文ごとに入れ替える：切り替えたい文章に data-easy="かんたん版の文章" を付ける。
   2) ページの要点だけを出す：<template data-easy-sum> の中に要点を書く。
      かんたん版では、この要点のカードが出る。
   かんたん版で見せないものには data-easy-hide を付ける。
   ボタンは全ページの右下に出る。選んだ状態は、ほかのページでも覚えている。
   書き方の決まり：分かち書きはしない。短い文を1行ずつ。難しい言葉には読みがなを付ける。 */
(function () {
  'use strict';
  var KEY = 'easyja';
  var d = document;
  var on = false;
  var btn, note;

  /* どのページにも出てくる短い言葉。data-easy が付いていないときだけ使う。 */
  var WORDS = {
    'お問い合わせ': '問い合わせ',
    'お問い合わせ →': '問い合わせ →',
    'お問い合わせ・採用': '問い合わせ・働きたい人',
    '本文へ移動': '本文へ進む',
    '所在地': '住所',
    '定員': '入れる人数',
    '年中無休': '毎日あいています',
    '送迎あり': '送迎があります（ルートは相談してください）',
    '空き状況': '空いている部屋',
    '空きあり': '空いています',
    '体験利用': 'ためしに使う',
    '工賃と利用料': 'もらえるお金と、払うお金',
    '仕事内容': '仕事の内容',
    '基本情報': 'きほんの情報',
    '事業所の基本情報': '事業所のきほんの情報',
    '毎月かかる費用': '毎月はらうお金',
    '見学・体験の流れ': '見学と体験の流れ',
    '見学と体験利用の流れ': '見学と体験の流れ',
    '見学・体験を申し込む': '見学・体験を申しこむ',
    '電話で相談する': '電話で相談する',
    '電話で確かめる': '電話で聞く',
    'LINEで確かめる': 'LINEで聞く',
    'フォームで確かめる': 'フォームで聞く',
    '支援者・ご家族の方へ': '支援者と家族の人へ',
    'あわせて読まれているページ': 'ほかのページ',
    'このページの内容': 'このページに書いてあること',
    '社歴・プレスリリース': 'これまでの歩みとお知らせ',
    '社歴・お知らせ': 'これまでの歩みとお知らせ',
    '社歴の一覧へ': '歩みの一覧へ',
    '← 社歴の一覧へ戻る': '← 歩みの一覧へ戻る',
    '概要': 'あらまし',
    '関連リンク': '関係するページ',
    'この件の窓口': '問い合わせ先',
    '個人情報保護方針': '個人情報の守り方',
    'アクセシビリティ方針': '見やすさ・使いやすさの方針',
    '私たちについて': 'グループについて',
    '投資家・パートナーの方へ': '投資家と取引先の人へ',
    '七つの拠点': '7つの場所',
    '送信する': '送る',
    '必須': '必ず書く',
    '任意': '書かなくてもいい',
    'お名前': '名前',
    '相談内容': '相談したいこと',
    'ご連絡先（メールまたは電話番号）': '連絡先（メールか電話番号）',
    '会社概要を見る': '会社の情報を見る',
    'うりぼラボとは': 'ラボって何？',
    '作業の種類': '仕事の種類',
    '見学・お問い合わせ': '見学・問い合わせ',
    'メールで相談する': 'メールで相談する',
    '全文を読む': '全部読む'
  };

  function read() { try { return localStorage.getItem(KEY) === '1'; } catch (e) { return false; } }
  function save(v) { try { localStorage.setItem(KEY, v ? '1' : '0'); } catch (e) {} }

  function css() {
    var s = d.createElement('style');
    var F = '"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans JP","Yu Gothic",Meiryo,system-ui,sans-serif';
    s.textContent =
      '#easyja-btn{position:fixed;right:16px;bottom:16px;z-index:2147483000;min-height:44px;padding:10px 18px;' +
      'border:2px solid #fff;border-radius:999px;background:#1f2a37;color:#fff;font:700 15px/1.3 ' + F + ';' +
      'box-shadow:0 2px 10px rgba(0,0,0,.35);cursor:pointer;max-width:calc(100vw - 32px)}' +
      '#easyja-btn:focus-visible{outline:3px solid #ffbf47;outline-offset:2px}' +
      '#easyja-btn[aria-pressed="true"]{background:#0b6b3a}' +
      '#easyja-note{position:fixed;left:12px;right:12px;bottom:72px;z-index:2147483000;margin:0 auto;max-width:560px;padding:12px 16px;' +
      'border-radius:10px;background:#fff;color:#1f2a37;border:2px solid #1f2a37;font:500 15px/1.6 ' + F + ';' +
      'box-shadow:0 2px 10px rgba(0,0,0,.25)}' +
      'html.easy-mode [data-easy-hide]{display:none!important}' +
      'html.easy-mode [data-easy]{word-break:normal;overflow-wrap:break-word;line-break:strict}' +
      'html.easy-mode p[data-easy],html.easy-mode li[data-easy],html.easy-mode dd[data-easy],html.easy-mode td[data-easy]{line-height:2}' +
      'html.easy-mode ruby rt{font-size:.55em;line-height:1;font-weight:400}' +
      '.easyja-sum{box-sizing:border-box;width:calc(100% - 32px);max-width:680px;margin:24px auto 32px;padding:24px 20px 28px;' +
      'background:#fff;color:#1f2a37;border:2px solid #1f2a37;border-radius:6px;text-align:left;' +
      'font:500 18px/2.1 ' + F + ';letter-spacing:.02em;word-break:normal;overflow-wrap:break-word;line-break:strict}' +
      '.easyja-sum *{box-sizing:border-box;color:inherit;font-family:inherit;text-shadow:none}' +
      '.easyja-sum .ej-label{margin:0 0 6px;font-size:14px;font-weight:700;line-height:1.6;color:#0b6b3a}' +
      '.easyja-sum .ej-title{margin:0 0 18px;font-size:24px;font-weight:700;line-height:1.7}' +
      '.easyja-sum .ej-h{margin:28px 0 8px;padding-top:18px;border-top:1px solid #c9ced6;font-size:20px;font-weight:700;line-height:1.7}' +
      '.easyja-sum p{margin:0 0 14px;font-size:18px;line-height:2.1}' +
      '.easyja-sum a{color:#0b5a8a;text-decoration:underline;text-underline-offset:3px}' +
      '.easyja-sum .ej-btns{display:grid;gap:10px;margin:22px 0 6px}' +
      '.easyja-sum .ej-btns a{display:block;min-height:52px;padding:11px 14px;border-radius:6px;background:#0b6b3a;color:#fff;' +
      'font-size:18px;font-weight:700;line-height:1.6;text-align:center;text-decoration:none}' +
      '.easyja-sum .ej-btns a.ej-sub{background:#fff;color:#0b6b3a;border:2px solid #0b6b3a}' +
      '.easyja-sum .ej-btns a:focus-visible,.easyja-sum a:focus-visible{outline:3px solid #ffbf47;outline-offset:2px}' +
      '.easyja-sum .ej-foot{margin:22px 0 0;padding-top:14px;border-top:1px solid #c9ced6;font-size:15px;line-height:1.9;color:#4a5563}' +
      '@media (min-width:720px){.easyja-sum{padding:32px 36px 36px;margin-top:40px}}' +
      '@media print{#easyja-btn,#easyja-note{display:none!important}}';
    d.head.appendChild(s);
  }

  // 画面の下に固定されたバー（電話・LINEなど）があれば、その上にボタンを置く
  function place() {
    var h = 0, all = d.body.getElementsByTagName('*');
    for (var i = 0; i < all.length; i++) {
      var el = all[i];
      if (el === btn || el === note) continue;
      var cs = getComputedStyle(el);
      if (cs.position === 'fixed' && cs.display !== 'none' && cs.visibility !== 'hidden') {
        var r = el.getBoundingClientRect();
        if (r.height > 0 && r.width > innerWidth * 0.5 && Math.abs(innerHeight - r.bottom) < 4) h = Math.max(h, r.height);
      }
    }
    btn.style.bottom = (16 + h) + 'px';
    if (note) note.style.bottom = (72 + h) + 'px';
  }

  // どのページにも出てくる短い言葉に、かんたん版を付ける（1回だけ）
  var worded = false;
  function words() {
    if (worded) return;
    worded = true;
    var els = d.body.querySelectorAll('a,button,span,summary,label,th,dt,dd,td,h2,h3,h4,p,li,b,strong,em,small,option');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el.children.length || el.hasAttribute('data-easy') || el.id === 'easyja-btn') continue;
      if (el.closest && el.closest('[data-easy],.easyja-sum')) continue;
      var t = (el.textContent || '').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '');
      if (t && Object.prototype.hasOwnProperty.call(WORDS, t)) el.setAttribute('data-easy', WORDS[t]);
    }
  }

  function swap(isOn) {
    var els = d.querySelectorAll('[data-easy]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el.getAttribute('data-orig') === null) el.setAttribute('data-orig', el.innerHTML);
      el.innerHTML = isOn ? el.getAttribute('data-easy') : el.getAttribute('data-orig');
    }
    return els.length;
  }

  // ページの要点カードを出す・消す
  function sums(isOn) {
    var live = d.querySelectorAll('.easyja-sum');
    for (var i = 0; i < live.length; i++) live[i].parentNode.removeChild(live[i]);
    var ts = d.querySelectorAll('template[data-easy-sum]');
    if (!isOn) return ts.length;
    for (var j = 0; j < ts.length; j++) {
      var box = d.createElement('section');
      box.className = 'easyja-sum';
      box.setAttribute('aria-label', 'このページのかんたん版');
      box.setAttribute('lang', 'ja');
      box.innerHTML = ts[j].innerHTML;
      ts[j].parentNode.insertBefore(box, ts[j]);
    }
    clearTop();
    var h1 = d.querySelector('h1'), t = d.querySelector('.easyja-sum .ej-title');
    if (t && !(h1 && h1.offsetParent !== null)) t.setAttribute('aria-level', '1');
    return ts.length;
  }

  // 画面の上に固定されたヘッダーがあるとき、要点カードがその下に隠れないようにする
  function clearTop() {
    var box = d.querySelector('.easyja-sum');
    if (!box) return;
    var h = 0, all = d.body.getElementsByTagName('*');
    for (var i = 0; i < all.length; i++) {
      var el = all[i];
      if (el.id === 'easyja-btn' || el.id === 'easyja-note') continue;
      var cs = getComputedStyle(el);
      if ((cs.position === 'fixed' || cs.position === 'sticky') && cs.display !== 'none' && cs.visibility !== 'hidden') {
        var r = el.getBoundingClientRect();
        if (r.height > 0 && r.height < innerHeight * 0.4 && r.width > innerWidth * 0.5 && r.top < 4 && r.top > -4) h = Math.max(h, r.bottom);
      }
    }
    box.style.marginTop = '';
    box.style.scrollMarginTop = (h + 12) + 'px';
    var top = box.getBoundingClientRect().top + (window.pageYOffset || 0);
    var need = Math.max(h + 16, 76);
    if (top < need) box.style.marginTop = (parseFloat(getComputedStyle(box).marginTop) + need - top) + 'px';
  }

  function showNote(msg) {
    if (!note) {
      note = d.createElement('p');
      note.id = 'easyja-note';
      note.setAttribute('role', 'status');
      d.body.appendChild(note);
    }
    note.textContent = msg;
  }
  function hideNote() { if (note && note.parentNode) { note.parentNode.removeChild(note); note = null; } }

  function apply(isOn, fromClick) {
    on = isOn;
    d.documentElement.classList.toggle('easy-mode', on);
    var m = sums(on);
    if (on) words();
    var n = swap(on);
    btn.setAttribute('aria-pressed', String(on));
    btn.textContent = on ? 'ふつうの文章にもどす' : 'わかりやすい日本語';
    if (on && n === 0 && m === 0) {
      showNote('このページのかんたん版は、準備中です。ほかのページは読めます。');
    } else {
      hideNote();
    }
    if (fromClick) {
      save(on);
      var top = d.querySelector('.easyja-sum');
      if (on && top && top.scrollIntoView) top.scrollIntoView({ block: 'start' });
    }
    place();
  }

  function init() {
    css();
    btn = d.createElement('button');
    btn.type = 'button';
    btn.id = 'easyja-btn';
    btn.setAttribute('aria-pressed', 'false');
    btn.textContent = 'わかりやすい日本語';
    btn.addEventListener('click', function () { apply(!on, true); });
    d.body.appendChild(btn);
    if (read()) apply(true, false);
    place();
    addEventListener('resize', function () { place(); clearTop(); });
    setTimeout(place, 600);
  }

  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', init); else init();
})();
