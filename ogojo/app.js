"use strict";
const cfg=window.OGOJO_CONFIG;
const colors=[
  {id:"01",m:"#efe6d3",s:"#f7f3ea",a:"#b9c6cf",pos:5,no:"No.01",mo:"1月",ti:"10:00",en:"1月 10:00",ja:"朝の光",hex:"#f1eadb",drop:"#b9c6cf",meaning:"",copy:""},
  {id:"02",m:"#9a94a3",s:"#b9bcc0",a:"#f4f2ee",pos:10,no:"No.02",mo:"2月",ti:"7:00",en:"2月 7:00",ja:"霜の朝",hex:"#a6a2ad",drop:"#f4f2ee",meaning:"",copy:""},
  {id:"03",m:"#c2a468",s:"#e3cf9f",a:"#f3ead8",pos:11,no:"No.03",mo:"3月",ti:"6:40",en:"3月 6:40",ja:"朝日",hex:"#c2a468",drop:"#f3ead8",meaning:"",copy:""},
  {id:"04",m:"#e09a84",s:"#eebfc4",a:"#c9a45a",pos:12,no:"No.04",mo:"4月",ti:"5:40",en:"4月 5:40",ja:"朝焼け",hex:"#e9a99a",drop:"#c9a45a",meaning:"",copy:""},
  {id:"05",m:"#f2efe8",s:"#8fc7d6",a:"#dfeef2",pos:9,no:"No.05",mo:"5月",ti:"6:30",en:"5月 6:30",ja:"朝凪",hex:"#8fc7d6",drop:"#f4f1ea",meaning:"",copy:""},
  {id:"06",m:"#b5c77a",s:"#4f8a5d",a:"#6b4a33",pos:2,no:"No.06",mo:"6月",ti:"15:00",en:"6月 15:00",ja:"木陰",hex:"#b5c77a",drop:"#3f7a52",meaning:"",copy:""},
  {id:"07",m:"#1f2f52",s:"#33466e",a:"#8fc7d6",pos:12,no:"No.07",mo:"7月",ti:"19:40",en:"7月 19:40",ja:"宵の口",hex:"#1f2f52",drop:"#8fc7d6",meaning:"",copy:""},
  {id:"08",m:"#a8273a",s:"#c2414d",a:"#d9b25f",pos:11,no:"No.08",mo:"8月",ti:"18:50",en:"8月 18:50",ja:"夕映え",hex:"#a8273a",drop:"#d9b25f",meaning:"",copy:""},
  {id:"09",m:"#3a2a45",s:"#8d8a93",a:"#e3a9b3",pos:12,no:"No.09",mo:"9月",ti:"18:30",en:"9月 18:30",ja:"薄暮",hex:"#3a2a45",drop:"#e3a9b3",meaning:"",copy:""},
  {id:"10",m:"#8a5a34",s:"#b6783c",a:"#efe6d3",pos:8,no:"No.10",mo:"10月",ti:"16:50",en:"10月 16:50",ja:"西日",hex:"#9a6534",drop:"#efe6d3",meaning:"",copy:""},
  {id:"11",m:"#4c2f6b",s:"#7d5c96",a:"#9fb0bf",pos:12,no:"No.11",mo:"11月",ti:"5:50",en:"11月 5:50",ja:"夜明け前",hex:"#4c2f6b",drop:"#9fb0bf",meaning:"",copy:""},
  {id:"12",m:"#161617",s:"#2c2c2f",a:"#eef3f6",pos:12,no:"No.12",mo:"12月",ti:"0:00",en:"12月 0:00",ja:"真夜中",hex:"#161617",drop:"#eef3f6",meaning:"",copy:""}
];
// 丸い絵の具に、差し色をひとしずく落とした色見本
const chip=c=>"radial-gradient(ellipse at 62% 37%,"+c.drop+" 0 9%,color-mix(in srgb,"+c.drop+" 72%,"+c.hex+") 18%,transparent 29%),radial-gradient(circle at 73% 56%,color-mix(in srgb,"+c.drop+" 72%,"+c.hex+") 0 3%,transparent 7%),radial-gradient(circle at 27% 22%,#ffffff50 0,transparent 45%),"+c.hex;
// 本体の並びの図。主役の大玉の高さを、その月その時刻の太陽の高さに合わせる
function strand(c,bonus,items,standalone=false){
  // SVG 描画ごとに固有の定義名を作り、2枚の図の色が干渉しないようにする。
  const prefix="strand"+(strand.serial=(strand.serial||0)+1)+"-";
  // 在庫表の形状・比率を採用。位置・色名・価格処理は変更しない。
  const stockProfiles={"01":{"main":{"shape":"fluted","w":18,"h":28,"finish":"pearl"},"support":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"accent":{"shape":"round","w":10,"h":10,"finish":"pearl","color":"#738b9d"},"accent2":{"shape":"rondelle","w":4,"h":3,"finish":"clear","color":"#a6b8c4"},"mini":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e3cfad"},"support2":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e9d7b9"},"contrast":{"shape":"rice","w":5,"h":7,"finish":"pearl","color":"#91a5b2"},"miniAccent":{"shape":"rice","w":5,"h":7,"finish":"pearl","color":"#91a5b2"},"miniMain":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e3cfad"},"sequence":["s","a","g","s2","d","M","R","s","a","g","s2","a2","s"]},"02":{"main":{"shape":"round","w":16,"h":16,"finish":"cat"},"support":{"shape":"round","w":6,"h":6,"finish":"pearl","color":"#9a9b99"},"accent":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"mini":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#9a8aa2"},"support2":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#91859b"},"contrast":{"shape":"baroque","w":6,"h":7,"finish":"pearl","color":"#48334f"},"miniAccent":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"miniMain":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#9a8aa2"},"sequence":["a","s","g","d","s","a","R","s2","g","a","M","d","s"]},"03":{"main":{"shape":"round","w":16,"h":16,"finish":"matte"},"support":{"shape":"baroque","w":10,"h":10,"finish":"matte","color":"#b28a59"},"accent":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e9d7b9"},"mini":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#bda06c"},"support2":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#c4a478"},"contrast":{"shape":"round","w":8,"h":8,"finish":"pearl","color":"#69483a"},"miniAccent":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e9d7b9"},"miniMain":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#bda06c"},"sequence":["s","a","g","d","s2","a","R","s","g","a","d","M","s2"]},"04":{"main":{"shape":"leaf","w":18,"h":25,"finish":"clear"},"support":{"shape":"baroque","w":5,"h":5,"finish":"pearl","color":"#bd8199"},"accent":{"shape":"round","w":8,"h":8,"finish":"pearl","color":"#a47738"},"support2":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#d4889f"},"mini":{"shape":"round","w":7,"h":7,"finish":"pearl","color":"#dc9a82"},"accent2":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"contrast":{"shape":"round","w":9,"h":9,"finish":"clear","color":"#8c2639"},"miniAccent":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#d4889f"},"miniMain":{"shape":"round","w":7,"h":7,"finish":"pearl","color":"#dc9a82"},"sequence":["s","a","g","s2","d","s","R","a","s2","g","s","a2","M"]},"05":{"main":{"shape":"irregular","w":15,"h":30,"finish":"gloss"},"support":{"shape":"dropfacet","w":6,"h":9,"finish":"clear","color":"#5aaec7"},"support2":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#8ed0dc"},"accent":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#8ed0dc"},"mini":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#f4eee2"},"accent2":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"contrast":{"shape":"facet","w":5,"h":5,"finish":"clear","color":"#1e7778"},"miniAccent":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#8ed0dc"},"miniMain":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#f4eee2"},"sequence":["a","s","g","d","s2","a2","R","s","d","M","a","g","s2"]},"06":{"main":{"shape":"drop","w":14,"h":20,"finish":"clear"},"support":{"shape":"facet","w":5,"h":5,"finish":"clear","color":"#3f8056"},"accent":{"shape":"round","w":8,"h":8,"finish":"pearl","color":"#69483a"},"mini":{"shape":"facet","w":3,"h":3,"finish":"clear","color":"#9dbb65"},"support2":{"shape":"round","w":8,"h":8,"finish":"pearl","color":"#6c8668"},"accent2":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e9d7b9"},"contrast":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e9d7b9"},"miniAccent":{"shape":"round","w":4,"h":4,"finish":"pearl","color":"#795338"},"miniMain":{"shape":"round","w":12,"h":12,"finish":"pearl","color":"#a5bd65"},"sequence":["a","s","M","s2","a2","a","R","s","g","a","s2","a2","s"]},"07":{"main":{"shape":"baroque","w":18,"h":18,"finish":"pearl"},"support":{"shape":"round","w":8,"h":8,"finish":"gloss","color":"#263e66"},"accent":{"shape":"dropfacet","w":6,"h":9,"finish":"clear","color":"#5aaec7"},"mini":{"shape":"round","w":7,"h":7,"finish":"gloss","color":"#243a61"},"support2":{"shape":"facet","w":5,"h":5,"finish":"clear","color":"#355078"},"accent2":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#8ed0dc"},"contrast":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"miniAccent":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#8ed0dc"},"miniMain":{"shape":"round","w":7,"h":7,"finish":"gloss","color":"#243a61"},"sequence":["d","s","a","s2","g","s","R","a","d","s","a2","s2","M"]},"08":{"main":{"shape":"round","w":16,"h":16,"finish":"cat"},"support":{"shape":"round","w":9,"h":9,"finish":"clear","color":"#8c2639"},"accent":{"shape":"round","w":8,"h":8,"finish":"pearl","color":"#a47738"},"mini":{"shape":"round","w":9,"h":9,"finish":"clear","color":"#a52f42"},"support2":{"shape":"facet","w":5,"h":5,"finish":"clear","color":"#ba4050"},"accent2":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"contrast":{"shape":"round","w":8,"h":8,"finish":"pearl","color":"#69483a"},"miniAccent":{"shape":"round","w":4,"h":4,"finish":"pearl","color":"#b98d46"},"miniMain":{"shape":"round","w":9,"h":9,"finish":"clear","color":"#a52f42"},"sequence":["s","a","g","a2","s","d","R","s","a","g","s2","M","a2"]},"09":{"main":{"shape":"oval","w":15,"h":22,"finish":"gloss"},"support":{"shape":"round","w":6,"h":6,"finish":"pearl","color":"#9a9b99"},"accent":{"shape":"round","w":10,"h":10,"finish":"pearl","color":"#c9909e"},"mini":{"shape":"baroque","w":6,"h":7,"finish":"pearl","color":"#46344c"},"support2":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#93869b"},"accent2":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#d4889f"},"contrast":{"shape":"baroque","w":6,"h":7,"finish":"pearl","color":"#48334f"},"miniAccent":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#d4889f"},"miniMain":{"shape":"baroque","w":6,"h":7,"finish":"pearl","color":"#46344c"},"sequence":["a","s","g","d","s2","a","R","s","a2","g","d","s","M"]},"10":{"main":{"shape":"oval","w":10,"h":16,"finish":"marble"},"support":{"shape":"dropfacet","w":8,"h":14,"finish":"clear","color":"#af7745"},"support2":{"shape":"round","w":8,"h":8,"finish":"gloss","color":"#956749"},"accent":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#e9d7b9"},"mini":{"shape":"round","w":4,"h":4,"finish":"pearl","color":"#825237"},"contrast":{"shape":"facet","w":5,"h":5,"finish":"clear","color":"#1e7778"},"miniAccent":{"shape":"facet","w":5,"h":5,"finish":"clear","color":"#1e7778"},"miniMain":{"shape":"round","w":8,"h":8,"finish":"gloss","color":"#a37143"},"sequence":["a","s","d","s2","g","a","R","s","M","d","s2","a","s"]},"11":{"main":{"shape":"round","w":16,"h":16,"finish":"gloss"},"support":{"shape":"baroque","w":6,"h":7,"finish":"pearl","color":"#48334f"},"support2":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#805398"},"accent":{"shape":"round","w":10,"h":10,"finish":"pearl","color":"#738b9d"},"mini":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#71528e"},"accent2":{"shape":"rondelle","w":4,"h":3,"finish":"clear","color":"#a6b8c4"},"contrast":{"shape":"baroque","w":5,"h":6,"finish":"pearl","color":"#eee5d8"},"miniAccent":{"shape":"rice","w":5,"h":7,"finish":"pearl","color":"#91a5b2"},"miniMain":{"shape":"baroque","w":6,"h":6,"finish":"pearl","color":"#624481"},"sequence":["s","a","g","s2","d","s","R","a","g","s2","a2","s","M"]},"12":{"main":{"shape":"fluted","w":18,"h":30,"finish":"goldgroove"},"support":{"shape":"round","w":8,"h":8,"finish":"gloss","color":"#212125"},"support2":{"shape":"fluted","w":12,"h":12,"finish":"gloss","color":"#302e30"},"accent":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#e3edea"},"mini":{"shape":"round","w":8,"h":8,"finish":"gloss","color":"#272528"},"accent2":{"shape":"dropfacet","w":6,"h":10,"finish":"clear","color":"#d0dde0"},"contrast":{"shape":"round","w":8,"h":8,"finish":"matte","color":"#c4a478"},"miniAccent":{"shape":"facet","w":4,"h":4,"finish":"clear","color":"#e3edea"},"miniMain":{"shape":"round","w":8,"h":8,"finish":"gloss","color":"#272528"},"sequence":["a","s","g","a2","s2","d","R","a","s","d","s2","a2","M"]}};
  const profile=stockProfiles[c.id];
  const ref=id=>"url(#"+prefix+id+")",G="#a28b68",cx=150;
  let y=40,o="",ringY=0;
  const mix=(a,b,t)=>{
    const a6=a.slice(1),b6=b.slice(1);
    return "#"+[0,2,4].map(i=>Math.round(parseInt(a6.slice(i,i+2),16)*(1-t)+parseInt(b6.slice(i,i+2),16)*t).toString(16).padStart(2,"0")).join("");
  };
  const g=(id,col,finish="gloss")=>{
    const matte=finish==="matte",clear=finish==="clear",pearl=finish==="pearl";
    const hi=matte?.33:pearl?.65:.85,lo=matte?.17:clear?.4:.32;
    return '<radialGradient id="'+prefix+id+'" cx="31%" cy="24%" r="82%" fx="27%" fy="21%"><stop offset="0" stop-color="'+mix(col,"#ffffff",hi)+'" stop-opacity="'+(clear?.82:1)+'"/><stop offset=".20" stop-color="'+mix(col,"#ffffff",matte?.17:.4)+'" stop-opacity="'+(clear?.76:1)+'"/><stop offset=".56" stop-color="'+col+'" stop-opacity="'+(clear?.88:1)+'"/><stop offset="1" stop-color="'+mix(col,"#211d1b",lo)+'"/></radialGradient>';
  };
  const metal='<linearGradient id="'+prefix+'metal" x1="0" y1="0" x2="1" y2="1" gradientUnits="objectBoundingBox"><stop offset="0" stop-color="#6c5636"/><stop offset=".24" stop-color="#d8c49d"/><stop offset=".48" stop-color="#a28b68"/><stop offset=".68" stop-color="#f2dfb7"/><stop offset="1" stop-color="#786344"/></linearGradient>';
  const cat='<linearGradient id="'+prefix+'cat" x1="0" y1="0" x2="1" y2="1"><stop offset=".27" stop-color="#fff" stop-opacity="0"/><stop offset=".43" stop-color="#fff" stop-opacity=".12"/><stop offset=".51" stop-color="#fff" stop-opacity=".58"/><stop offset=".59" stop-color="#fff" stop-opacity=".14"/><stop offset=".73" stop-color="#fff" stop-opacity="0"/></linearGradient>';
  const paths={
    round:"M0 -1 A1 1 0 1 1 0 1 A1 1 0 1 1 0 -1Z",
    oval:"M0 -1 C.71 -1 1 -.63 1 0 S.70 1 0 1 S-1 .62 -1 0 S-.72 -1 0 -1Z",
    fluted:"M0 -1 C.50 -.99 .91 -.66 .98 -.22 C1.04 .19 .92 .66 .56 .88 Q.28 1 0 1 Q-.30 1 -.6 .88 C-.91 .66 -1.04 .20 -.98 -.20 C-.92 -.65 -.50 -.99 0 -1Z",
    leaf:"M.04 -1 C.36 -.86 .84 -.52 .97 -.06 C1.06 .31 .55 .77 -.04 1 C-.43 .86 -.88 .55 -.98 .11 C-1.07 -.3 -.59 -.7 .04 -1Z",
    irregular:"M-.18 -.99 Q.30 -1.04 .63 -.78 L.91 -.46 Q1.03 -.04 .88 .30 L.69 .76 Q.34 1.05 -.15 .97 L-.63 .82 Q-.95 .60 -.94 .30 L-.99 -.24 Q-.92 -.62 -.49 -.80Z",
    drop:"M0 -1 C.24 -.79 .43 -.55 .70 -.20 C1.08 .20 1.09 .63 .67 .87 C.33 1.08 -.32 1.08 -.67 .87 C-1.09 .63 -1.08 .20 -.68 -.22 C-.42 -.58 -.24 -.79 0 -1Z",
    baroque:"M-.13 -.98 C.23 -1.04 .59 -.83 .79 -.59 C1.01 -.36 .90 -.14 .98 .10 C1.05 .42 .78 .77 .45 .91 C.19 1.03 -.03 .91 -.28 .98 C-.54 .95 -.85 .71 -.89 .43 C-1.06 .20 -.98 -.08 -.94 -.36 C-.89 -.69 -.50 -.92 -.13 -.98Z",
    rice:"M0 -1 C.50 -.95 .95 -.49 .98 -.08 C1.02 .30 .80 .77 .25 .98 Q0 1 -.25 .98 C-.80 .76 -1.02 .29 -.98 -.08 C-.95 -.49 -.5 -.95 0 -1Z",
    facet:"M0 -1 L.66 -.68 1 0 .66 .68 0 1 -.66 .68 -1 0 -.66 -.68Z",
    rondelle:"M-.56 -1 H.56 L1 -.10 .56 1 H-.56 L-1 .10Z",
    dropfacet:"M0 -1 L.47 -.64 .88 -.18 1 .38 .62 .84 0 1 -.62 .84 -1 .38 -.88 -.18 -.47 -.64Z"
  };
  let beadNo=0;
  const bead=(x,yy,r,id,p,role="support",slot=null)=>{
    p=p||{shape:"round",w:1,h:1,finish:"gloss"};
    const a=p.w/p.h,scale=p.finish==="matte"?.91:.96,rx=Math.min(r,r*a)*scale,ry=Math.min(r,r/a)*scale;
    const path=paths[p.shape]||paths.round,clip=prefix+"clip"+(++beadNo);
    let detail="";
    const groove=(d,col,opacity,w)=>'<path d="'+d+'" fill="none" stroke="'+col+'" opacity="'+opacity+'" stroke-width="'+w+'" stroke-linecap="round" vector-effect="non-scaling-stroke"/>';
    if(p.shape==="fluted"){
      const col=p.finish==="goldgroove"?"#b59a65":"#66594a",op=p.finish==="goldgroove"?.9:.3;
      for(const q of [-.66,-.34,0,.34,.66])detail+=groove("M"+(q*.26)+" -.96 Q"+(q*1.55)+" 0 "+(q*.26)+" .96",col,op,1.05);
      detail+=groove("M-.12 -.93 Q-.30 0 -.12 .91","#fff",.24,.75);
    }
    if(p.shape==="leaf"){
      detail+=groove("M.04 -.98 Q-.10 .05 -.04 .98","#6f4b3f",.46,1.2);
      for(const q of [-.48,-.13,.23,.53]){
        detail+=groove("M-.04 "+(q+.22)+" Q-.52 "+q+" -.80 "+(q-.27),"#704339",.27,.8);
        detail+=groove("M-.04 "+(q+.22)+" Q.48 "+q+" .80 "+(q-.27),"#fff",.33,.8);
      }
    }
    if(p.shape==="drop")detail+=groove("M0 -.85 Q.37 -.16 -.25 .56 Q-.15 .83 .19 .94","#74834c",.46,1.2)+groove("M-.08 -.59 Q-.58 .05 -.48 .59","#fff",.42,.9);
    if(p.finish==="cat")detail+='<path d="'+path+'" fill="'+ref("cat")+'"/>';
    if(p.finish==="marble"){
      detail+=groove("M-.95 -.7 Q-.30 -.78 .03 -.38 T1 -.16","#d6a06a",.6,4.5)
        +groove("M-1 .13 Q-.32 -.18 .35 .28 T1 .72","#482c23",.46,3.8)
        +groove("M-.8 .76 Q-.21 .48 .35 .64 L.65 .85","#e1af83",.44,2.3);
    }
    if(["facet","rondelle","dropfacet"].includes(p.shape)){
      detail+='<path d="M0 -1 L-.36 -.16 -.95 0 -.52 -.68Z" fill="#fff" opacity=".32"/><path d="M0 -1 L.36 -.16 .95 0 .52 -.68Z" fill="#fff" opacity=".15"/><path d="M-.36 -.16 L.36 -.16 .5 .33 0 .62 -.5 .33Z" fill="#fff" opacity=".19"/><path d="M0 1 L.50 .36 .85 .43 .66 .68Z" fill="#211d1b" opacity=".18"/>';
    }
    if(p.finish!=="matte"){
      detail+='<ellipse cx="-.28" cy="-.41" rx=".20" ry=".10" transform="rotate(-27 -.28 -.41)" fill="#fff" opacity="'+(p.finish==="pearl"?.39:.57)+'"/>';
      detail+=groove("M.22 .81 Q.66 .62 .79 .23","#fff",.17,.85);
    }
    const data=slot===null?"":' data-slot="'+slot+'"';
    return '<g class="inventory-bead" data-part-role="'+role+'"'+data+' transform="translate('+x+' '+yy+') scale('+rx+' '+ry+')"><defs><clipPath id="'+clip+'"><path d="'+path+'"/></clipPath></defs><path d="'+path+'" fill="'+ref(id)+'" stroke="#382c21" stroke-opacity=".33" stroke-width=".75" vector-effect="non-scaling-stroke"/><g clip-path="url(#'+clip+')">'+detail+'</g></g>';
  };
  const link=(x,y1,y2)=>'<line x1="'+x+'" y1="'+y1+'" x2="'+x+'" y2="'+y2+'" stroke="#756044" stroke-width="3.1" stroke-linecap="round"/><line x1="'+(x-.65)+'" y1="'+y1+'" x2="'+(x-.65)+'" y2="'+y2+'" stroke="#e0caa4" stroke-width="1" stroke-linecap="round"/>';
  const ring=(x,yy,rx,ry,w)=>'<ellipse cx="'+x+'" cy="'+yy+'" rx="'+rx+'" ry="'+ry+'" fill="none" stroke="#685436" stroke-width="'+(w+.8)+'"/><ellipse cx="'+x+'" cy="'+yy+'" rx="'+rx+'" ry="'+ry+'" fill="none" stroke="'+ref("metal")+'" stroke-width="'+w+'"/>';
  // カニカンの口に中央リングの金属線が通る構造。柄を伸ばしたり、別の輪に掛けたりしない。
  const clasp=(attached=true)=>'<g class="direct-clasp"'+(attached?' data-connection="central-ring"':"")+' transform="scale(.78)"><path d="M-1 -6 C-8 -6 -9 1 -7 7 Q-5 15 0 17 Q7 15 8 7 C10 0 6 -4 2 -5" fill="none" stroke="#5f4b31" stroke-width="5" stroke-linecap="round"/><path d="M-1 -6 C-8 -6 -9 1 -7 7 Q-5 15 0 17 Q7 15 8 7 C10 0 6 -4 2 -5" fill="none" stroke="'+ref("metal")+'" stroke-width="3.9" stroke-linecap="round"/><path d="M2 -5 L-2 3" stroke="#b49a67" stroke-width="2.3" stroke-linecap="round"/><path d="M6 6 l4 2 l-1 4" fill="none" stroke="#6f5534" stroke-width="2.2" stroke-linecap="round"/><ellipse cx="0" cy="20" rx="3.4" ry="3.3" fill="none" stroke="'+ref("metal")+'" stroke-width="2.8"/></g>';
  const roles={M:"main",s:"support",s2:"support2",a:"accent",a2:"accent2",d:"contrast"};
  const spacer={shape:"rondelle",w:3,h:2,finish:"gloss",color:G};
  const colorFor=(p,key,palette)=>p.color||(key==="main"?palette.m:key==="support"||key==="support2"?palette.s:palette.a);
  // 共通の3cmモジュール：カニカン／金具の小座／月の中小玉／小さな白パール。
  // 白パールは在庫表No.64、No.308等にある約3〜5mmの小粒を想定。
  const tail={shape:"baroque",w:3,h:3.5,finish:"pearl",color:"#f5ecd9"};
  const modulePart=(m,isBonus,k)=>{
    const sp=stockProfiles[m.id],small=sp.miniMain,accent=sp.miniAccent;
    let out="<defs>"+g(k+"m",small.color||m.m,small.finish)+g(k+"a",accent.color||m.a,accent.finish)+g(k+"w",tail.color,tail.finish)+"</defs>";
    let by=3;
    const coreRadius=Math.min(11,Math.max(8.5,Math.max(small.w,small.h)*1.35));
    const parts=isBonus?[[7.5,k+"a",accent],[2.5,"gg",spacer],[12,k+"m",small],[2.5,"gg",spacer],[8,k+"a",accent],[3.8,k+"w",tail]]:[[2.6,"gg",spacer],[coreRadius,k+"m",small],[3.5,k+"w",tail]];
    for(const [r,id,part] of parts){
      out+=link(0,by-2,by+2*r);by+=r;out+=bead(0,by,r,id,part,isBonus?"bonus-mini":"attachment-mini");by+=r+2;
    }
    return out;
  };
  let defs=metal+cat+g("gg",G);
  if(standalone){
    return '<svg viewBox="-22 -8 44 66" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><defs>'+defs+'</defs>'+clasp(false)+'<g transform="translate(0 15.6)">'+modulePart(c,false,"single")+'</g></svg>';
  }
  for(const key of Object.values(roles)){
    if(profile[key])defs+=g("p"+key,colorFor(profile[key],key,c),profile[key].finish);
  }
  // 配色は一色の繰り返しにしない。主役と第7の金輪を固定したまま、
  // 中玉にも差し色を配し、月ごとに玉の形・大きさ・配置を変える。
  for(let k=0;k<13;k++){
    const token=profile.sequence[k];
    if(k===6){o+=link(cx,y-3,y)+'<g data-part-role="ring" data-slot="7">'+ring(cx,y+15,12,14.5,4)+'</g>';ringY=y+15;y+=33;continue}
    const key=roles[token],part=token==="g"?spacer:profile[key];
    const role=token==="M"?"main":token==="g"?"spacer":token==="a"||token==="a2"||token==="d"?"accent":"support";
    const id=token==="g"?"gg":"p"+key;
    // 3–10mmの実在する中小玉を、単なる点にならないように模式図で描く。主役の位置は元の番号を維持。
    const r=token==="M"?27:token==="g"?5.5:Math.min(15,Math.max(8.3,Math.max(part.w,part.h)*1.38));
    o+=link(cx,y-3,y+2*r);y+=r;o+=bead(cx,y,r,id,part,role,k+1);y+=r+3;
  }
  let extra="";
  const hang=(bonus?[{t:"charm",c:c,bonus:true}]:[]).concat(items||[]);
  // 1つずつ直接掛けたカニカン。重なり方が分かるように扇状に開く模式図。
  const layouts=[
    {theta:.20,angle:-24},{theta:Math.PI-.20,angle:24},
    {theta:-.55,angle:-54},{theta:Math.PI+.55,angle:54},
    {theta:-1.13,angle:-78},{theta:Math.PI+1.13,angle:78}
  ];
  hang.slice(0,6).forEach((it,i)=>{
    const l=layouts[i],ax=cx+12*Math.cos(l.theta),ay=ringY+14.5*Math.sin(l.theta);
    // 接点は楕円の周上。金具そのものがリングをくぐり、カニカン下の丸カンに各パーツが付く。
    const radians=l.angle*Math.PI/180,eyeX=ax-15.6*Math.sin(radians),eyeY=ay+15.6*Math.cos(radians);
    const swivel=l.angle*.48;
    extra+='<g class="strand-attachment" data-attachment-length="'+(it.t==="charm"?(it.bonus?"5cm":"3cm"):"individual")+'"><g transform="translate('+ax+' '+ay+') rotate('+l.angle+')">'+clasp()+'</g><g transform="translate('+eyeX+' '+eyeY+') rotate('+swivel+')">';
    const bx=0;let by=4;
    if(it.t==="charm"){
      extra+=modulePart(it.c,Boolean(it.bonus),"h"+i);
    }else if(it.t==="key"){
      extra+=ring(bx,by+9,8,8,2.5)+'<path d="M'+bx+' '+(by+17)+' v22 m0 -6 h6 m-6 -6 h5" fill="none" stroke="'+ref("metal")+'" stroke-width="3.6" stroke-linecap="round"/>';
    }else if(it.t==="whistle"){
      extra+='<rect x="'+(bx-5.5)+'" y="'+by+'" width="11" height="32" rx="4" fill="'+ref("metal")+'" stroke="#685436" stroke-width=".8"/><rect x="'+(bx-2.5)+'" y="'+(by+20)+'" width="5" height="6" rx="1" fill="#4e3c25" opacity=".78"/><path d="M'+(bx-3)+' '+(by+5)+' v11" stroke="#f5e3bd" stroke-opacity=".7" fill="none" stroke-width=".8"/>';
    }else if(it.t==="lip"){
      extra+='<rect x="'+(bx-6.5)+'" y="'+by+'" width="13" height="40" rx="4" fill="#f1e7d6" stroke="#a79a84" stroke-width=".9"/><path d="M'+(bx-4.6)+' '+(by+5)+' v31" stroke="#fff" stroke-opacity=".75" stroke-width="1.4"/><path d="M'+(bx-6.5)+' '+(by+13)+' h13" stroke="#b4a58e" stroke-width="1"/><rect x="'+(bx-7.5)+'" y="'+(by+15)+'" width="15" height="5" rx="2" fill="#b1a18c"/>';
    }else if(it.t==="hand"){
      extra+='<path d="M'+(bx-9)+' '+by+' h18 l-3 38 h-12 z" fill="#f4eee4" stroke="#a89a84" stroke-width=".9"/><path d="M'+(bx-7)+' '+(by+4)+' h14 M'+(bx-4)+' '+(by+10)+' l1 23" stroke="#d3c5b1" stroke-width="1" fill="none"/><rect x="'+(bx-8)+'" y="'+(by+10)+'" width="16" height="5" rx="2" fill="#b1a18c"/><rect x="'+(bx-5)+'" y="'+(by+38)+'" width="10" height="8" rx="2" fill="'+ref("metal")+'" stroke="#786449" stroke-width=".6"/>';
    }
    extra+="</g></g>";
  });
  const H=y+46;
  return '<svg viewBox="0 0 300 '+H+'" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><defs>'+defs+'</defs>'+ring(cx,22,13,13,4.7)+link(cx,35,40)+o+link(cx,y-3,y+6)+ring(cx,y+20,10,14,4)+extra+'</svg>';
}
const chipBox=c=>"radial-gradient(circle at 56% 44%,"+c.drop+" 0 5%,color-mix(in srgb,"+c.drop+" 55%,"+c.hex+") 8%,transparent 12%),radial-gradient(circle at 62% 53%,color-mix(in srgb,"+c.drop+" 70%,"+c.hex+") 0 1.4%,transparent 3%),radial-gradient(circle at 50% 50%,"+c.hex+" 0 36%,transparent 36.6%),#f6f2eb";
const bags=[{name:"黒",id:"black",hex:"#272624"},{name:"生成り",id:"ivory",hex:"#e6d8c0"},{name:"茶",id:"brown",hex:"#855b39"}];
const $=id=>document.getElementById(id);

// 付けた姿の図。1mm＝2の実寸比で描く。輪は根本・中ほど・先端の3か所
function hang3(c,bonus){
  const S=2,L=cfg.bodyLengthMm||140,RP=cfg.ringPos||.4,CL=12,TOPY=10,CX=220,OY=26,G="#a28b68",INK="#211d1b";
  const ringY={top:TOPY,mid:Math.round(L*RP),tip:L};
  const list=[{id:"_lip",name:"リップホルダー（付属）",len:70,w:13,t:"lip",at:"mid",fixed:true}];
  if(bonus)list.push({id:"_bonus",name:"5cmチャーム（はじまりの44本）",len:50,w:9,t:"charm",at:"mid",fixed:true,col:c});
  cart.months.forEach(i=>list.push({id:"_m"+i,name:colors[i].en+"のチャーム",len:30,w:9,t:"charm",at:"mid",fixed:true,col:colors[i]}));
  cart.items.forEach(id=>{const it=ATT.find(x=>x.id===id);list.push({id,name:it.name,len:it.len,w:it.w,t:it.t,at:posOf(id)})});
  const side={top:[78,122,166],mid:[-78,-122,-166,-200],tip:[0,-34,34]},used={top:0,mid:0,tip:0};
  let total=L,over=[],o="";
  const shape=(it,x,y,bad)=>{
    const h=it.len*S,w=it.w*S,st=bad?"#9a3443":INK,f=bad?"#f3dcdc":"#fdfcf9";
    let s='<line x1="'+x+'" y1="'+(y-CL*S+5)+'" x2="'+x+'" y2="'+y+'" stroke="'+G+'" stroke-width="2.4"/><circle cx="'+x+'" cy="'+(y-CL*S)+'" r="5" fill="none" stroke="'+G+'" stroke-width="2.4"/>';
    if(it.t==="key"){const r=w/2;s+='<ellipse cx="'+x+'" cy="'+(y+r*1.25)+'" rx="'+r+'" ry="'+(r*1.25)+'" fill="#2b2a2e" stroke="'+st+'"/><rect x="'+(x-5)+'" y="'+(y+r*2.4)+'" width="10" height="'+(h-r*2.4)+'" rx="2" fill="#d9d5cd" stroke="'+st+'"/>';}
    else if(it.t==="hand"){s+='<rect x="'+(x-w*.3)+'" y="'+y+'" width="'+(w*.6)+'" height="'+(h*.2)+'" rx="3" fill="'+f+'" stroke="'+st+'"/><path d="M'+(x-w*.36)+' '+(y+h*.2)+' L'+(x+w*.36)+' '+(y+h*.2)+' L'+(x+w/2)+' '+(y+h)+' L'+(x-w/2)+' '+(y+h)+' Z" fill="'+f+'" stroke="'+st+'"/>';}
    else if(it.t==="charm"){const k=Math.max(3,Math.round(it.len/9));for(let i=0;i<k;i++)s+='<circle cx="'+x+'" cy="'+(y+8+i*(h-16)/(k-1))+'" r="'+(i%2?6:8)+'" fill="'+(i%2?it.col.s:it.col.m)+'" stroke="'+st+'" stroke-width=".8"/>';}
    else{s+='<rect x="'+(x-w/2)+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="6" fill="'+f+'" stroke="'+st+'"/><line x1="'+(x-w/2)+'" y1="'+(y+h*.28)+'" x2="'+(x+w/2)+'" y2="'+(y+h*.28)+'" stroke="'+st+'" stroke-width=".8"/>';}
    return s;
  };
  list.forEach(it=>{
    const ry=ringY[it.at],slot=side[it.at][Math.min(used[it.at]++,side[it.at].length-1)],end=ry+CL+it.len,bad=it.at!=="tip"&&end>L;
    total=Math.max(total,end);if(bad)over.push(it.name);
    const x=CX+slot,y0=OY+ry*S,y=y0+CL*S;
    const arm=slot?'<path d="M'+CX+' '+y0+' Q'+(CX+slot/2)+' '+(y0-12)+' '+x+' '+y0+'" fill="none" stroke="'+G+'" stroke-width="2.2"/>':"";
    const btn=it.fixed?'':' data-move="'+it.id+'" role="button" tabindex="0" aria-label="'+it.name+'。いまは'+RING_JA[it.at]+'の輪。押すと付ける場所が変わります" style="cursor:pointer"';
    o+='<g class="strand-attachment"'+btn+'>'+arm+shape(it,x,y,bad)+'</g>';
  });
  let r='';
  for(let mm=0;mm<=total+4;mm+=10){const y=OY+mm*S,big=mm%50===0;r+='<line x1="'+(big?16:22)+'" y1="'+y+'" x2="30" y2="'+y+'" stroke="#b9ae9d"/>';if(big)r+='<text x="13" y="'+(y+4)+'" text-anchor="end" font-size="11" fill="#5c5650">'+(mm/10)+'</text>';}
  r+='<text x="30" y="14" text-anchor="middle" font-size="10" fill="#5c5650">cm</text><line x1="30" y1="'+OY+'" x2="30" y2="'+(OY+total*S)+'" stroke="#b9ae9d"/>';
  const yE=OY+L*S;
  r+='<line x1="46" y1="'+yE+'" x2="412" y2="'+yE+'" stroke="#b9ae9d" stroke-dasharray="4 4"/><text x="412" y="'+(yE-6)+'" text-anchor="end" font-size="11" fill="#5c5650">本体の先端</text>';
  let b='<circle cx="'+CX+'" cy="'+(OY+2)+'" r="8" fill="none" stroke="'+G+'" stroke-width="3"/>';
  const n=Math.max(5,Math.round(L/11)),pal=[c.m,c.s,c.m,c.a];
  for(let i=0;i<n;i++){const y=OY+16+i*((L*S-26)/(n-1)),big=i===Math.min(n-1,Math.round((c.pos||6)/12*(n-1)));b+='<circle cx="'+CX+'" cy="'+y+'" r="'+(big?13:i%3===0?9:6.5)+'" fill="'+pal[i%4]+'" stroke="#00000022"/>';}
  ["top","mid","tip"].forEach(k=>{const y=OY+ringY[k]*S;b+='<circle cx="'+CX+'" cy="'+y+'" r="6" fill="#fdfcf9" stroke="'+G+'" stroke-width="3"/><text x="'+(CX+(k==="mid"?16:-16))+'" y="'+(y+4)+'" text-anchor="'+(k==="mid"?"start":"end")+'" font-size="11" fill="#5c5650">'+RING_JA[k]+'</text>';});
  hang3.info={total,over};
  return '<svg viewBox="0 0 430 '+(OY+total*S+26)+'" role="img" aria-label="本体に物を付けた姿。実寸の比率"><g font-family="sans-serif">'+r+b+o+'</g></svg>';
}
// アタッチメント。価格・セット割・付けられる数は config.js で変えられる
const ATT=[
  {id:"key",t:"key",name:"キーリング",desc:"先端に。バッグから引けば、鍵に手が届く。",len:75,w:26,at:"tip"},
  {id:"whistle",t:"whistle",name:"ホイッスル",desc:"夜道のお守りに。",len:45,w:11,at:"mid"},
  {id:"hand",t:"hand",name:"ハンドクリームホルダー",desc:"根本に。20mlのチューブが、本体の丈に収まる。",len:85,w:30,at:"top"},
  {id:"lip",t:"lip",name:"リップホルダー（2本目）",desc:"1本は本体に付属。色つきと保湿で使い分けに。",len:70,w:13,at:"mid"}
];
const cart={items:[],months:[],pos:{}};
const RINGS=["top","mid","tip"],RING_JA={top:"根本",mid:"中ほど",tip:"先端"};
const posOf=id=>cart.pos[id]||ATT.find(x=>x.id===id).at;
function moveItem(id){cart.pos[id]=RINGS[(RINGS.indexOf(posOf(id))+1)%3];render()}
const yen=n=>"¥"+n.toLocaleString("ja-JP");
const attCount=()=>cart.items.length+cart.months.length;
function attTotal(){const p=cfg.attachPrices||{};return cart.items.reduce((a,id)=>a+(p[id]||0),0)+cart.months.length*(p.month||0)}
const hangItems=()=>cart.months.map(i=>({t:"charm",c:colors[i]})).concat(cart.items.map(id=>({t:ATT.find(a=>a.id===id).t})));
function toggleItem(id){const i=cart.items.indexOf(id);if(i>=0)cart.items.splice(i,1);else if(attCount()<(cfg.attachSlots||4))cart.items.push(id);render()}
function toggleMonth(i){const k=cart.months.indexOf(i);if(k>=0)cart.months.splice(k,1);else if(attCount()<(cfg.attachSlots||4))cart.months.push(i);render()}
function setPreset(items,months){cart.items=items.slice();cart.months=months.slice();render();$("attachFigure").scrollIntoView({behavior:"smooth",block:"nearest"})}
function renderAttach(c,bonusLeft){
  const slots=cfg.attachSlots||4,n=attCount(),p=cfg.attachPrices||{},bd=cfg.attachFreeShip,total=attTotal(),body=cfg.plannedPrice,free=Boolean(bd&&n>=bd.count);
  $("attachFigure").innerHTML=hang3(c,bonusLeft);
  $("attachFigure").querySelectorAll("[data-move]").forEach(g=>{const f=()=>moveItem(g.dataset.move);g.addEventListener("click",f);g.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();f()}})});
  {const i=hang3.info,cm=(i.total/10).toFixed(1);$("lenText").textContent=i.over.length?"全体の長さ 約"+cm+"cm。"+i.over.join("、")+"が、本体の先端より下に出ます。図の中で押して、付ける輪を変えてみてください。":"全体の長さ 約"+cm+"cm。根本と中ほどに付けた物は、本体の丈に収まっています。";$("lenText").classList.toggle("warn",i.over.length>0);}
  $("slotDots").innerHTML=Array.from({length:slots},(_,i)=>'<i class="'+(i<n?"on":"")+'"></i>').join("");
  $("slotText").textContent=n===0?"3か所の輪が空いています。好きなものを足せます。":n<slots?"あと"+(slots-n)+"つ足せます。":"輪がいっぱいになりました。";
  $("bundleText").textContent=!bd?"":free?"送料が無料になりました。":"あと"+(bd.count-n)+"つ足すと、送料が無料になります。";
  $("modalShip").textContent=free?"無料":"¥"+Number(cfg.shippingFee||0).toLocaleString("ja-JP");
  $("bundleBar").style.width=(bd?Math.min(100,n/bd.count*100):0)+"%";
  document.querySelectorAll("[data-att]").forEach(b=>{const on=cart.items.includes(b.dataset.att);b.setAttribute("aria-pressed",String(on));b.querySelector(".att-act").textContent=on?"外す":"＋ 足す";b.disabled=!on&&n>=slots});
  document.querySelectorAll("[data-attmonth]").forEach(b=>{const i=+b.dataset.attmonth,on=cart.months.includes(i);b.setAttribute("aria-pressed",String(on));b.disabled=!on&&n>=slots});
  $("attachSum").textContent=n?"本体 "+yen(body)+" ＋ アタッチメント"+n+"つ "+yen(total)+" ＝ "+yen(body+total)+"（税込）"+(free?"・送料無料":""):"本体 "+yen(body)+"（税込）";
  document.querySelectorAll("[data-total]").forEach(e=>e.textContent=yen(body+total));
  const names=cart.months.map(i=>colors[i].en+"のチャーム").concat(cart.items.map(id=>ATT.find(a=>a.id===id).name));
  $("modalAttach").textContent=n?"アタッチメント："+names.join("、"):"アタッチメント：なし";
  $("modalAttachPrice").textContent=n?yen(total)+"（税込）":"—";
  $("modalTotal").textContent=yen(body+total)+"（税込）";
}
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
$("bonusHanging").hidden=Boolean(inventory&&inventory.bonusRemaining===0);$("strandStage").innerHTML=strand(c,bonusLeft,hangItems());renderAttach(c,bonusLeft);$("bagVisual").setAttribute("aria-label",c.en+" "+c.ja+"の本体の並びの図。主役の大玉の高さを、その時刻の太陽の高さに合わせています。中ほどの金の輪に、カニカンでチャームやキーホルダーを付けられます。");
$("orderColor").textContent=label;$("stickyName").textContent=label;$("modalColor").textContent=label;$("modalBonus").hidden=!bonusLeft;
$("shareStatus").textContent="";
$("stockStatus").textContent=inventory ? (chosenAvailable?"この色は、いまお受けできます。":"この色は、いま受付を止めています。")+(bonusLeft?"":" 5cmチャームの特典は終了しました。") : "各色の受付状況は、受付開始時に表示します。";
document.querySelectorAll("[data-idx]").forEach(b=>{let i=+b.dataset.idx; b.setAttribute("aria-pressed",String(i===idx));b.disabled=Boolean(inventory&&!inventory.colors[colors[i].id]);b.querySelector(".swatch-count").textContent=inventory&&b.disabled ? "受付停止中" : "";});
document.querySelectorAll("[data-bag]").forEach(b=>b.setAttribute("aria-pressed",String(+b.dataset.bag===bag)));
$("stockBlock").hidden=!inventory;
if(inventory){$("totalStock").textContent=inventory.bonusRemaining;$("totalStockLabel").textContent="はじまりの44本 残り";$("stockSub").textContent="ご注文数に連動";}
$("modalShip").textContent=(cfg.attachFreeShip&&attCount()>=cfg.attachFreeShip.count)?"無料":"¥"+Number(cfg.shippingFee||0).toLocaleString("ja-JP");
if(cfg.cartUrl){$("payment").disabled=false;$("payment").textContent="ご注文手続きへ";$("checkoutStatus").textContent="次の画面（STORES）で、色とアタッチメントをもう一度お選びください。";}else if(cfg.enabled&&inventory&&inventory.accepting&&chosenAvailable){$("payment").disabled=false;$("payment").textContent="オンライン決済へ";$("checkoutStatus").textContent="次の画面で送料・合計金額を確認できます。";}else{$("payment").disabled=true;$("payment").textContent="受付開始までお待ちください";}
if(document.querySelector("[data-use='3']").getAttribute("aria-pressed")==="true") $("useVisual").style.background=chipBox(c);
}
colors.forEach((c,i)=>{const b=document.createElement("button");b.className="swatch";b.dataset.idx=i;b.type="button";b.setAttribute("aria-label",c.en+" "+c.ja);b.innerHTML='<span class="swatch-ring"><span class="gem" style="--gem:'+c.hex+';background:'+chip(c)+'"></span></span><span>'+c.mo+'<br>'+c.ti+'</span><span class="swatch-count"></span>';b.addEventListener("click",()=>{idx=i;render()});$("swatches").append(b)});
bags.forEach((x,i)=>{const b=document.createElement("button");b.type="button";b.className="bag-choice";b.dataset.bag=i;b.innerHTML='<span style="background:'+x.hex+'"></span>'+x.name;b.addEventListener("click",()=>{bag=i;render()});$("bags").append(b)});
ATT.forEach(a=>{const b=document.createElement("button");b.type="button";b.className="att-card";b.dataset.att=a.id;b.innerHTML='<span class="att-name">'+a.name+'</span><span class="att-desc">'+a.desc+'</span><span class="att-price">'+yen((cfg.attachPrices||{})[a.id]||0)+'</span><span class="att-act">＋ 足す</span>';b.addEventListener("click",()=>toggleItem(a.id));$("attList").append(b)});
colors.forEach((c,i)=>{const b=document.createElement("button");b.type="button";b.className="att-month";b.dataset.attmonth=i;b.setAttribute("aria-label",c.en+" "+c.ja+"のチャームを足す");b.innerHTML='<span class="att-charm-preview">'+strand(c,false,[],true)+'</span><span>'+c.mo+'</span>';b.addEventListener("click",()=>toggleMonth(i));$("attMonths").append(b)});
$("monthPrice").textContent=yen((cfg.attachPrices||{}).month||0);document.querySelectorAll("[data-setprice]").forEach(e=>e.textContent="3つ "+yen(3*((cfg.attachPrices||{}).month||0))+"・送料無料");
document.querySelectorAll("[data-preset]").forEach(b=>b.addEventListener("click",()=>{const k=b.dataset.preset;if(k==="daily")setPreset(["key","hand","lip"],[]);else if(k==="night")setPreset(["whistle","key","hand"],[]);else if(k==="gift")setPreset([],[(idx+2)%12,(idx+5)%12,(idx+9)%12]);else setPreset([],[])}));
document.querySelectorAll("[data-color]").forEach(b=>b.addEventListener("click",()=>{$("color").scrollIntoView({behavior:"smooth"});}));
let lastFocus=null;
function openDialog(d){lastFocus=document.activeElement;d.showModal();document.body.classList.add("dialog-open");}
document.querySelectorAll("[data-reserve]").forEach(b=>b.addEventListener("click",()=>{render();openDialog($("checkout"))}));
document.querySelectorAll("dialog").forEach(d=>{d.querySelectorAll("[data-close]").forEach(b=>b.addEventListener("click",()=>d.close()));d.addEventListener("close",()=>{document.body.classList.remove("dialog-open");lastFocus?.focus()}); d.addEventListener("click",e=>{if(e.target===d)d.close()});});
$("share").addEventListener("click",async()=>{let url=new URL(location.href);url.searchParams.set("color",colors[idx].id);url.hash="color";let message="Ogojo｜私の色は "+colors[idx].en+"（"+colors[idx].ja+"）。";try{if(navigator.share)await navigator.share({title:"Ogojo",text:message,url:url.href});else{await navigator.clipboard.writeText(url.href);$("shareStatus").textContent="選択カラーのリンクをコピーしました。"}}catch(e){if(e.name!=="AbortError")$("shareStatus").textContent="共有できない場合は、ブラウザの共有機能をご利用ください。"}});
$("menu").addEventListener("click",()=>{let open=$("menu").getAttribute("aria-expanded")==="true";$("menu").setAttribute("aria-expanded",String(!open));$("nav").classList.toggle("open",!open)});
$("nav").querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{$("nav").classList.remove("open");$("menu").setAttribute("aria-expanded","false")}));
$("useTabs").querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{const [copy,cls,alt]=useContent[+b.dataset.use];$("useCopy").textContent=copy;$("useVisual").className="use-visual "+cls;$("useVisual").setAttribute("aria-label",alt);$("useVisual").style.background=cls==="bonus"?chipBox(colors[idx]):"";$("useTabs").querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));}));
$("legalBtn").onclick=()=>{$("policyTitle").textContent="特定商取引法に基づく表記";$("policyText").innerHTML="<dl class=\"legal-list\"><div><dt>販売業者</dt><dd>合同会社Uribo（うりぼラボ）</dd></div><div><dt>運営責任者</dt><dd>代表社員　藤原　寛</dd></div><div><dt>所在地</dt><dd>〒892-0802　鹿児島県鹿児島市清水町12-15　ロイヤルハイツ清水102号室</dd></div><div><dt>電話番号</dt><dd>070-8482-5454（平日10時〜16時）</dd></div><div><dt>メールアドレス</dt><dd>info@urilabo.com</dd></div><div><dt>販売価格</dt><dd>各商品のページに税込価格で表示しています（バッグチャーム 4,400円、アタッチメント 1つ1,100円）。</dd></div><div><dt>商品代金以外の必要料金</dt><dd>送料 全国一律800円。アタッチメントを3つ足すと無料です。</dd></div><div><dt>お支払い方法</dt><dd>クレジットカードほか、ご注文画面に表示される方法からお選びいただけます。</dd></div><div><dt>お支払い時期</dt><dd>ご注文時にお支払いが確定します。</dd></div><div><dt>商品の引渡時期</dt><dd>受注生産のため、ご注文から約4〜6週間でお届けします。</dd></div><div><dt>返品・キャンセル</dt><dd>受注生産のため、お客様のご都合による返品・キャンセルはお受けできません。色の変更は、ご注文から3日以内にご連絡いただければ承ります。</dd></div><div><dt>不良品の対応</dt><dd>届いた品に不良があった場合は、到着後7日以内に上記の連絡先へお知らせください。送料は当方の負担で、交換または返金いたします。</dd></div></dl>";openDialog($("policy"))};
$("privacyBtn").onclick=()=>{$("policyTitle").textContent="プライバシーについて";$("policyText").innerHTML="<p>このページでは、お名前・お届け先・カード情報をお預かりしません。ご注文の際にご入力いただく情報は、決済とお届けを受け持つ STORES のしくみでお預かりし、商品の制作・発送・ご連絡のためだけに使います。</p>";openDialog($("policy"))};
async function syncInventory(){if(!cfg.enabled)return;try{const res=await fetch(cfg.inventoryEndpoint,{cache:"no-store"});if(!res.ok)throw Error();const v=await res.json();if(!Number.isInteger(v.bonusRemaining)||v.bonusRemaining<0||typeof v.accepting!=="boolean"||!colors.every(c=>Number.isInteger(v.colors?.[c.id])&&v.colors[c.id]>=0))throw Error();inventory=v;if(!v.colors[colors[idx].id]){const i=colors.findIndex(c=>v.colors[c.id]>0);if(i>=0)idx=i;}render()}catch{inventory=null;render();$("stockStatus").textContent="受付状況を確認できません。しばらくしてから再度お試しください。"}}
$("payment").addEventListener("click",async()=>{if(cfg.cartUrl){try{const u=new URL(cfg.cartUrl);if(u.protocol==="https:")location.assign(u.href);}catch{}return;}if(!cfg.enabled||!inventory)return;const p=$("payment");p.disabled=true;p.textContent="確認中…";try{const res=await fetch(cfg.checkoutEndpoint,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({color:colors[idx].id,quantity:1,attachments:cart.items,monthCharms:cart.months.map(i=>colors[i].id)})});if(!res.ok)throw Error();const j=await res.json();const u=new URL(j.checkoutUrl);if(u.protocol!=="https:")throw Error();location.assign(u.href);}catch{$("checkoutStatus").textContent="決済の準備ができませんでした。受付状況を確認し直します。";await syncInventory();}});
if(cfg.launchDate)$("launchDate").textContent=cfg.launchDate;else if(cfg.cartUrl)$("launchDate").textContent="受付中";if(cfg.cartUrl)$("orderNote").textContent="お支払いと配送先の入力は、次の画面（STORES）で行います。";if(cfg.leadTime){$("deliveryDate").textContent=cfg.leadTime;$("modalDelivery").textContent=cfg.leadTime;}if(cfg.shipping)$("shipping").textContent=cfg.shipping;
render();syncInventory();if(cfg.enabled)setInterval(syncInventory,30000);

(()=>{const bar=$("stickyOrder"),mark=$("collection");const check=()=>{bar.hidden=mark.getBoundingClientRect().top>innerHeight*0.6};addEventListener("scroll",check,{passive:true});addEventListener("resize",check);check()})();
