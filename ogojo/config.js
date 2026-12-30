// 受注生産版。決済・送料・特商法表記がそろってから enabled を true にする。
window.OGOJO_CONFIG = {
  enabled: false,
  inventoryEndpoint: "/api/ogojo/inventory",
  checkoutEndpoint: "/api/ogojo/checkout",
  launchDate: null,
  leadTime: "ご注文から約4〜6週間",
  shipping: null,
  currency: "JPY",
  plannedPrice: 4400,
  plannedBonusCount: 44,
  // ここから下はアタッチメントの設定。金額・数・割引はすべて仮
  attachSlots: 4,
  // どれでも1つ同じ値段にして、迷わず足せるようにする
  attachPrices: { month: 1100, key: 1100, whistle: 1100, hand: 1100, lip: 1100 },
  // 値引きはしない。3つ足すと送料が無料になる
  attachFreeShip: { count: 3 }
};
