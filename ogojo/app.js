"use strict";
const cfg=window.OGOJO_CONFIG;
const colors=[
  {id:"01",no:"No.01",mo:"1月",ti:"10:00",en:"1月 10:00",ja:"朝の光",hex:"#f1eadb",drop:"#b9c6cf",meaning:"",copy:""},
  {id:"02",no:"No.02",mo:"2月",ti:"7:00",en:"2月 7:00",ja:"霜の朝",hex:"#a6a2ad",drop:"#f4f2ee",meaning:"",copy:""},
  {id:"03",no:"No.03",mo:"3月",ti:"6:40",en:"3月 6:40",ja:"朝日",hex:"#c2a468",drop:"#f3ead8",meaning:"",copy:""},
  {id:"04",no:"No.04",mo:"4月",ti:"5:40",en:"4月 5:40",ja:"朝焼け",hex:"#e9a99a",drop:"#c9a45a",meaning:"",copy:""},
  {id:"05",no:"No.05",mo:"5月",ti:"6:30",en:"5月 6:30",ja:"朝凪",hex:"#8fc7d6",drop:"#f4f1ea",meaning:"",copy:""},
  {id:"06",no:"No.06",mo:"6月",ti:"15:00",en:"6月 15:00",ja:"木陰",hex:"#b5c77a",drop:"#3f7a52",meaning:"",copy:""},
  {id:"07",no:"No.07",mo:"7月",ti:"19:40",en:"7月 19:40",ja:"宵の口",hex:"#1f2f52",drop:"#8fc7d6",meaning:"",copy:""},
  {id:"08",no:"No.08",mo:"8月",ti:"18:50",en:"8月 18:50",ja:"夕映え",hex:"#a8273a",drop:"#d9b25f",meaning:"",copy:""},
  {id:"09",no:"No.09",mo:"9月",ti:"18:30",en:"9月 18:30",ja:"薄暮",hex:"#3a2a45",drop:"#e3a9b3",meaning:"",copy:""},
  {id:"10",no:"No.10",mo:"10月",ti:"16:50",en:"10月 16:50",ja:"西日",hex:"#9a6534",drop:"#efe6d3",meaning:"",copy:""},
  {id:"11",no:"No.11",mo:"11月",ti:"5:50",en:"11月 5:50",ja:"夜明け前",hex:"#4c2f6b",drop:"#9fb0bf",meaning:"",copy:""},
  {id:"12",no:"No.12",mo:"12月",ti:"0:00",en:"12月 0:00",ja:"真夜中",hex:"#161617",drop:"#eef3f6",meaning:"",copy:""}
];
// 丸い絵の具に、差し色をひとしずく落とした色見本
const chip=c=>"radial-gradient(circle at 63% 37%,"+c.drop+" 0 11%,color-mix(in srgb,"+c.drop+" 55%,"+c.hex+") 17%,transparent 25%),radial-gradient(circle at 74% 52%,color-mix(in srgb,"+c.drop+" 70%,"+c.hex+") 0 3%,transparent 6%),radial-gradient(circle at 32% 26%,#ffffff38 0,transparent 42%),"+c.hex;
const chipBox=c=>"radial-gradient(circle at 56% 44%,"+c.drop+" 0 5%,color-mix(in srgb,"+c.drop+" 55%,"+c.hex+") 8%,transparent 12%),radial-gradient(circle at 62% 53%,color-mix(in srgb,"+c.drop+" 70%,"+c.hex+") 0 1.4%,transparent 3%),radial-gradient(circle at 50% 50%,"+c.hex+" 0 36%,transparent 36.6%),#f6f2eb";
const bags=[{name:"黒",id:"black",hex:"#272624"},{name:"生成り",id:"ivory",hex:"#e6d8c0"},{name:"茶",id:"brown",hex:"#855b39"}];
const $=id=>document.getElementById(id);
let idx=Math.max(0,colors.findIndex(c=>c.id===new URLSearchParams(location.search).get("color"))), bag=2, inventory=null;
const useContent=[
["専用リップホルダーで、リップクリームを探さず取り出せるように。","lip","リップホルダーの使用イメージ"],
["ホイッスルなどの小物を取り付け、必要なときに手に取りやすく。","whistle","ホイッスルの使用イメージ"],
["鍵をバッグの中に掛けておけば、奥まで探す手間を省けます。","keys","鍵の使用イメージ"],
["最初の44本にお付けする5cmチャームで、いつものバッグに選んだ色を加えて。","bonus","選んだ色の5cmチャームの使用イメージ"]
];
const cImage=(i)=>(7.17+(i%3)*42.83)+"% "+(Math.floor(i/3)*42.83)+"%";
const swatchImage=(i)=>(15.17+(i%3)*34.83)+"% "+(17.75+Math.floor(i/3)*34.83)+"%";
function render(){
const c=colors[idx]; const label=c.en+" "+c.ja; const chosenAvailable=inventory && inventory.colors[c.id]>0; const bonusLeft=!inventory||inventory.bonusRemaining>0;
document.documentElement.style.setProperty("--chosen",c.hex);
$("colorName").textContent=c.en;$("colorJa").textContent=c.ja;$("month").textContent="Ogojo COLOR "+c.no;$("meaning").textContent=c.meaning;$("colorCopy").textContent=c.copy;
$("charmPhoto").style.background=chipBox(c);["orderSwatch","modalSwatch","stickyColor"].forEach(k=>$(k).style.background=chip(c));$("charmPhoto").setAttribute("aria-label",c.en+" "+c.ja+"の色見本");
$("bagPanel").style.backgroundPosition=(bag*50)+"% center";$("bagPanel").className="preview-clip-panel "+bags[bag].id;$("bagVisual").setAttribute("aria-label",bags[bag].name+"のバッグと"+c.ja+"の装着イメージ。本体中央の舟形リングに5cmチャームを取り付けています。");
$("bonusHanging").hidden=Boolean(inventory&&inventory.bonusRemaining===0);
$("orderColor").textContent=label;$("stickyName").textContent=label;$("modalColor").textContent=label;$("modalBonus").hidden=!bonusLeft;
$("shareStatus").textContent="";
$("stockStatus").textContent=inventory ? (chosenAvailable?"この色は、いまお受けできます。":"この色は、いま受付を止めています。")+(bonusLeft?"":" 5cmチャームの特典は終了しました。") : "各色の受付状況は、受付開始時に表示します。";
document.querySelectorAll("[data-idx]").forEach(b=>{let i=+b.dataset.idx; b.setAttribute("aria-pressed",String(i===idx));b.disabled=Boolean(inventory&&!inventory.colors[colors[i].id]);b.querySelector(".swatch-count").textContent=inventory&&b.disabled ? "受付停止中" : "";});
document.querySelectorAll("[data-bag]").forEach(b=>b.setAttribute("aria-pressed",String(+b.dataset.bag===bag)));
$("stockBlock").hidden=!inventory;
if(inventory){$("totalStock").textContent=inventory.bonusRemaining;$("totalStockLabel").textContent="はじまりの44本 残り";$("stockSub").textContent="ご注文数に連動";}
if(cfg.enabled&&inventory&&inventory.accepting&&chosenAvailable){$("payment").disabled=false;$("payment").textContent="オンライン決済へ";$("checkoutStatus").textContent="次の画面で送料・合計金額を確認できます。";}else{$("payment").disabled=true;$("payment").textContent="決済サービス接続待ち";}
if(document.querySelector("[data-use='3']").getAttribute("aria-pressed")==="true") $("useVisual").style.background=chipBox(c);
}
colors.forEach((c,i)=>{const b=document.createElement("button");b.className="swatch";b.dataset.idx=i;b.type="button";b.setAttribute("aria-label",c.en+" "+c.ja);b.innerHTML='<span class="swatch-ring"><span class="gem" style="--gem:'+c.hex+';background:'+chip(c)+'"></span></span><span>'+c.mo+'<br>'+c.ti+'</span><span class="swatch-count"></span>';b.addEventListener("click",()=>{idx=i;render()});$("swatches").append(b)});
bags.forEach((x,i)=>{const b=document.createElement("button");b.type="button";b.className="bag-choice";b.dataset.bag=i;b.innerHTML='<span style="background:'+x.hex+'"></span>'+x.name;b.addEventListener("click",()=>{bag=i;render()});$("bags").append(b)});
document.querySelectorAll("[data-color]").forEach(b=>b.addEventListener("click",()=>{$("color").scrollIntoView({behavior:"smooth"});}));
let lastFocus=null;
function openDialog(d){lastFocus=document.activeElement;d.showModal();document.body.classList.add("dialog-open");}
document.querySelectorAll("[data-reserve]").forEach(b=>b.addEventListener("click",()=>{render();openDialog($("checkout"))}));
document.querySelectorAll("dialog").forEach(d=>{d.querySelectorAll("[data-close]").forEach(b=>b.addEventListener("click",()=>d.close()));d.addEventListener("close",()=>{document.body.classList.remove("dialog-open");lastFocus?.focus()}); d.addEventListener("click",e=>{if(e.target===d)d.close()});});
$("share").addEventListener("click",async()=>{let url=new URL(location.href);url.searchParams.set("color",colors[idx].id);url.hash="color";let message="Ogojo｜私の色は "+colors[idx].en+"（"+colors[idx].ja+"）。";try{if(navigator.share)await navigator.share({title:"Ogojo",text:message,url:url.href});else{await navigator.clipboard.writeText(url.href);$("shareStatus").textContent="選択カラーのリンクをコピーしました。"}}catch(e){if(e.name!=="AbortError")$("shareStatus").textContent="共有できない場合は、ブラウザの共有機能をご利用ください。"}});
$("menu").addEventListener("click",()=>{let open=$("menu").getAttribute("aria-expanded")==="true";$("menu").setAttribute("aria-expanded",String(!open));$("nav").classList.toggle("open",!open)});
$("nav").querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{$("nav").classList.remove("open");$("menu").setAttribute("aria-expanded","false")}));
$("useTabs").querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{const [copy,cls,alt]=useContent[+b.dataset.use];$("useCopy").textContent=copy;$("useVisual").className="use-visual "+cls;$("useVisual").setAttribute("aria-label",alt);$("useVisual").style.background=cls==="bonus"?chipBox(colors[idx]):"";$("useTabs").querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));}));
$("legalBtn").onclick=()=>{$("policyTitle").textContent="特定商取引法に基づく表記（準備中）";$("policyText").innerHTML="<p>販売事業者・所在地・連絡先・販売価格・送料・支払方法・引渡時期（ご注文から約4〜6週間）・返品条件（受注生産のためお客様都合の返品不可）は、受付開始に先立って正式に掲載します。現在は販売を行っていません。</p>";openDialog($("policy"))};
$("privacyBtn").onclick=()=>{$("policyTitle").textContent="プライバシーについて";$("policyText").innerHTML="<p>この確認版では、氏名・配送先・カード情報等を収集しません。実際の販売時の個人情報取扱いは、受付開始前に正式にご案内します。</p>";openDialog($("policy"))};
async function syncInventory(){if(!cfg.enabled)return;try{const res=await fetch(cfg.inventoryEndpoint,{cache:"no-store"});if(!res.ok)throw Error();const v=await res.json();if(!Number.isInteger(v.bonusRemaining)||v.bonusRemaining<0||typeof v.accepting!=="boolean"||!colors.every(c=>Number.isInteger(v.colors?.[c.id])&&v.colors[c.id]>=0))throw Error();inventory=v;if(!v.colors[colors[idx].id]){const i=colors.findIndex(c=>v.colors[c.id]>0);if(i>=0)idx=i;}render()}catch{inventory=null;render();$("stockStatus").textContent="受付状況を確認できません。しばらくしてから再度お試しください。"}}
$("payment").addEventListener("click",async()=>{if(!cfg.enabled||!inventory)return;const p=$("payment");p.disabled=true;p.textContent="確認中…";try{const res=await fetch(cfg.checkoutEndpoint,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({color:colors[idx].id,quantity:1})});if(!res.ok)throw Error();const j=await res.json();const u=new URL(j.checkoutUrl);if(u.protocol!=="https:")throw Error();location.assign(u.href);}catch{$("checkoutStatus").textContent="決済の準備ができませんでした。受付状況を確認し直します。";await syncInventory();}});
if(cfg.launchDate)$("launchDate").textContent=cfg.launchDate;if(cfg.leadTime){$("deliveryDate").textContent=cfg.leadTime;$("modalDelivery").textContent=cfg.leadTime;}if(cfg.shipping)$("shipping").textContent=cfg.shipping;
render();syncInventory();if(cfg.enabled)setInterval(syncInventory,30000);

(()=>{const bar=$("stickyOrder"),mark=$("collection");const check=()=>{bar.hidden=mark.getBoundingClientRect().top>innerHeight*0.6};addEventListener("scroll",check,{passive:true});addEventListener("resize",check);check()})();
