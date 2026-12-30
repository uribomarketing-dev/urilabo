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
  plannedBonusCount: 44
};
