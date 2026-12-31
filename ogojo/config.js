// 受注生産版。cartUrl にカート（STORES）の商品ページのURLを入れると、注文ボタンが開く。
// enabled は自前の受付APIを使うときだけ true にする（カートにつなぐ場合は false のまま）。
window.OGOJO_CONFIG = {
  enabled: false,
  cartUrl: null,
  inventoryEndpoint: "/api/ogojo/inventory",
  checkoutEndpoint: "/api/ogojo/checkout",
  launchDate: null,
  leadTime: "ご注文から約4〜6週間",
  shipping: "全国一律 800円（アタッチメントを3つ足すと無料）",
  shippingFee: 800,
  currency: "JPY",
  plannedPrice: 4400,
  plannedBonusCount: 44,
  // ここから下はアタッチメントの設定（2027-01-01 確定）
  // 図の実寸（mm）。本体の長さと、中ほどの輪の位置（上からの割合）
  bodyLengthMm: 140,
  ringPos: 0.4,
  attachSlots: 4,
  // どれでも1つ同じ値段にして、迷わず足せるようにする
  attachPrices: { month: 1100, key: 1100, whistle: 1100, hand: 1100, lip: 1100 },
  // 値引きはしない。3つ足すと送料が無料になる
  attachFreeShip: { count: 3 }
};
