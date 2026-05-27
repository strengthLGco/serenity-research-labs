// =============================================================================
// SERENITY RESEARCH LABS — PRODUCT AVAILABILITY / PREORDER CONTROL
// =============================================================================
// Minimum viable inventory switchboard. Product pages keep normal Add-to-Cart by
// default, but Josh/Hermes can flip specific products to preorder/back-in-stock
// without editing each product page again.
//
// Runtime overrides for QA/ops:
//   ?interest_state=preorder
//   localStorage.setItem("serenity_product_states", JSON.stringify({"retatrutide":"preorder"}))
//
(function () {
  const DEFAULT_STATES = window.SERENITY_PRODUCT_STATES || {
    // Example manual launch switches:
    // "retatrutide": "preorder",
    // "glow": "back_in_stock"
  };

  function getQueryState() {
    try {
      return new URLSearchParams(window.location.search).get("interest_state") || "";
    } catch (_) {
      return "";
    }
  }

  function getStoredStates() {
    try {
      return JSON.parse(localStorage.getItem("serenity_product_states") || "{}");
    } catch (_) {
      return {};
    }
  }

  function normalizeState(state) {
    return String(state || "in_stock").toLowerCase().replace(/-/g, "_");
  }

  function labelForState(state) {
    if (state === "preorder") return "Preorder available";
    if (state === "back_in_stock" || state === "sold_out") return "Currently sold out";
    return "In stock";
  }

  function applyAvailabilityState() {
    const button = document.getElementById("add-to-cart-btn");
    if (!button) return;
    const productId = button.dataset.productId || "";
    const storedStates = getStoredStates();
    const queryState = getQueryState();
    const state = normalizeState(queryState || storedStates[productId] || DEFAULT_STATES[productId] || button.dataset.interestState || "in_stock");
    button.dataset.interestState = state;
    document.documentElement.dataset.serenityInterestState = state;

    const badge = document.createElement("div");
    badge.className = "mb-4 inline-flex items-center rounded-full border border-slate-200 bg-white px-3 py-1 text-[11px] font-black uppercase tracking-[0.18em] text-slate-600";
    badge.textContent = labelForState(state);
    const existing = document.getElementById("serenity-availability-badge");
    if (!existing) {
      badge.id = "serenity-availability-badge";
      button.insertAdjacentElement("beforebegin", badge);
    } else {
      existing.textContent = badge.textContent;
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", applyAvailabilityState);
  } else {
    applyAvailabilityState();
  }
})();
