// =============================================================================
// SERENITY RESEARCH LABS — SHARED CART SYSTEM
// All product pages and checkout include this file.
// Cart data lives in localStorage so it persists across pages.
// =============================================================================


const SerenityLifecycle = (() => {
  const EMAIL_KEY = "serenity_lead_email";
  const PHONE_KEY = "serenity_lead_phone";
  const NAME_KEY = "serenity_lead_name";
  const AFFILIATE_ATTRIBUTION_KEY = "serenity_affiliate_attribution";
  const viewedProducts = new Set();

  function safeStorageGet(key) {
    try { return localStorage.getItem(key) || ""; } catch (_) { return ""; }
  }

  function getQueryParam(name) {
    try { return new URLSearchParams(window.location.search).get(name) || ""; } catch (_) { return ""; }
  }

  function getStoredAffiliateAttribution() {
    try { return JSON.parse(localStorage.getItem(AFFILIATE_ATTRIBUTION_KEY) || "{}"); } catch (_) { return {}; }
  }

  function storeAffiliateAttribution(values) {
    if (!values.affiliateCode && !values.affiliateSource) return values;
    try { localStorage.setItem(AFFILIATE_ATTRIBUTION_KEY, JSON.stringify(values)); } catch (_) {}
    return values;
  }

  function getAffiliateAttributionPayload() {
    const stored = getStoredAffiliateAttribution();
    const values = {
      affiliateCode: getQueryParam("affiliate_code") || getQueryParam("aff") || getQueryParam("ref") || stored.affiliateCode || "",
      affiliateSource: getQueryParam("affiliate_source") || getQueryParam("partner") || stored.affiliateSource || "",
    };
    return storeAffiliateAttribution(values);
  }

  function getContact() {
    return {
      name: safeStorageGet(NAME_KEY),
      email: safeStorageGet(EMAIL_KEY),
      phone: safeStorageGet(PHONE_KEY),
    };
  }

  function getAttribution() {
    return {
      source: window.location.pathname,
      landingPath: `${window.location.pathname}${window.location.search}`,
      pageTitle: document.title || "",
      referrer: document.referrer || "",
      referrerDomain: (() => {
        try { return document.referrer ? new URL(document.referrer).hostname : ""; } catch (_) { return ""; }
      })(),
      utmSource: getQueryParam("utm_source"),
      utmMedium: getQueryParam("utm_medium"),
      utmCampaign: getQueryParam("utm_campaign"),
      utmContent: getQueryParam("utm_content"),
      utmTerm: getQueryParam("utm_term"),
      ...getAffiliateAttributionPayload(),
    };
  }

  function normalizeCartItems(items) {
    return (items || []).map((item) => ({
      id: item.id,
      name: item.name,
      quantity: item.qty || item.quantity || 1,
      price: item.price || 0,
      subscription: item.subscription || "one-time",
    }));
  }

  async function track(event, payload = {}) {
    try {
      const body = {
        event,
        ...getContact(),
        ...getAttribution(),
        captureContext: payload.captureContext || payload.capture_context || "site_event",
        ...payload,
      };
      await fetch("/api/lifecycle-event", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
    } catch (error) {
      console.warn("Serenity lifecycle track failed", event, error);
    }
  }

  function trackProductViewFromButton(addBtn) {
    if (!addBtn || !addBtn.dataset.productId) return;
    const viewKey = `${window.location.pathname}:${addBtn.dataset.productId}`;
    if (viewedProducts.has(viewKey)) return;
    viewedProducts.add(viewKey);
    track("Viewed Product", {
      productContext: addBtn.dataset.productId,
      productId: addBtn.dataset.productId,
      productName: addBtn.dataset.productName || "",
      cartItems: normalizeCartItems(SerenityCart.getCart()),
      cartValue: SerenityCart.getTotal(),
      captureContext: "product_detail_view",
    });
  }

  return { track, getContact, getAttribution, normalizeCartItems, trackProductViewFromButton };
})();

window.SerenityLifecycle = SerenityLifecycle;

const SerenityCart = (() => {
  const STORAGE_KEY = "serenity_cart";

  // ---------------------------------------------------------------------------
  // Core cart operations
  // ---------------------------------------------------------------------------
  function getCart() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    } catch {
      return [];
    }
  }

  function saveCart(cart) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(cart));
  }

  function addItem(product) {
    const cart = getCart();
    const subscription = product.subscription || "one-time";
    const existing = cart.find(item => item.id === product.id && (item.subscription || "one-time") === subscription);
    if (existing) {
      existing.qty += product.qty || 1;
    } else {
      cart.push({
        id: product.id,
        name: product.name,
        desc: product.desc || "",
        price: product.price,
        qty: product.qty || 1,
        icon: product.icon || "science",
        subscription: subscription,
        subscriptionLabel: product.subscriptionLabel || "One-time purchase",
        discount: product.discount || 0,
      });
    }
    saveCart(cart);
    updateCartBadge();
    return cart;
  }

  function removeItem(productId) {
    let cart = getCart().filter(item => item.id !== productId);
    saveCart(cart);
    updateCartBadge();
    return cart;
  }

  function updateQty(productId, qty) {
    const cart = getCart();
    const item = cart.find(i => i.id === productId);
    if (item) {
      item.qty = Math.max(1, qty);
    }
    saveCart(cart);
    updateCartBadge();
    return cart;
  }

  function clearCart() {
    localStorage.removeItem(STORAGE_KEY);
    updateCartBadge();
  }

  function getTotal() {
    return getCart().reduce((sum, item) => sum + item.price * item.qty, 0);
  }

  function getItemCount() {
    return getCart().reduce((sum, item) => sum + item.qty, 0);
  }

  // ---------------------------------------------------------------------------
  // Badge — updates the cart icon count on any page
  // ---------------------------------------------------------------------------
  function updateCartBadge() {
    const count = getItemCount();
    const badges = document.querySelectorAll("[data-cart-badge]");
    badges.forEach(badge => {
      if (count > 0) {
        badge.textContent = count > 9 ? "9+" : count;
        badge.classList.remove("hidden");
      } else {
        badge.classList.add("hidden");
      }
    });
  }

  // ---------------------------------------------------------------------------
  // Product page: quantity selector + add to cart
  // ---------------------------------------------------------------------------
  function initProductPage() {
    let qty = 1;
    const qtyDisplay = document.querySelector("[data-qty-display]");
    const minusBtn = document.querySelector("[data-qty-minus]");
    const plusBtn = document.querySelector("[data-qty-plus]");
    const addBtns = document.querySelectorAll("[data-add-to-cart]");

    if (!addBtns.length) return; // not a commerce page

    SerenityLifecycle.trackProductViewFromButton(addBtns[0]);

    if (minusBtn) {
      minusBtn.addEventListener("click", () => {
        qty = Math.max(1, qty - 1);
        if (qtyDisplay) qtyDisplay.textContent = qty;
      });
    }

    if (plusBtn) {
      plusBtn.addEventListener("click", () => {
        qty = Math.min(10, qty + 1);
        if (qtyDisplay) qtyDisplay.textContent = qty;
      });
    }

    addBtns.forEach(addBtn => {
      addBtn.addEventListener("click", (e) => {
        e.preventDefault();
        const product = {
          id: addBtn.dataset.productId,
          name: addBtn.dataset.productName,
          desc: addBtn.dataset.productDesc || "",
          price: parseFloat(addBtn.dataset.productPrice),
          icon: addBtn.dataset.productIcon || "science",
          qty: addBtn.id === "add-to-cart-btn" ? qty : 1,
          subscription: addBtn.dataset.subscription || "one-time",
          subscriptionLabel: addBtn.dataset.subscriptionLabel || "One-time purchase",
          discount: parseInt(addBtn.dataset.discount || "0", 10),
        };

        const updatedCart = addItem(product);
        SerenityLifecycle.track("Added To Cart", {
          productContext: product.id,
          productId: product.id,
          productName: product.name,
          cartItems: SerenityLifecycle.normalizeCartItems(updatedCart),
          cartValue: SerenityCart.getTotal(),
          captureContext: "product_detail_add_to_cart",
        });

        // Visual feedback
        const origText = addBtn.textContent;
        addBtn.textContent = addBtn.id === "add-to-cart-btn" ? "✓ Added to Cart" : "✓ Added";
        addBtn.classList.add("!bg-green-600", "!text-white");
        setTimeout(() => {
          addBtn.textContent = origText;
          addBtn.classList.remove("!bg-green-600", "!text-white");
        }, 1500);
      });
    });

    // Also wire up legacy cross-sell "add" buttons if present
    document.querySelectorAll("[data-cross-sell-add]").forEach(btn => {
      btn.addEventListener("click", (e) => {
        e.preventDefault();
        const product = {
          id: btn.dataset.productId,
          name: btn.dataset.productName,
          desc: btn.dataset.productDesc || "",
          price: parseFloat(btn.dataset.productPrice),
          icon: btn.dataset.productIcon || "science",
          qty: 1,
          subscription: btn.dataset.subscription || "one-time",
          subscriptionLabel: btn.dataset.subscriptionLabel || "One-time purchase",
          discount: parseInt(btn.dataset.discount || "0", 10),
        };
        const updatedCart = addItem(product);
        SerenityLifecycle.track("Added To Cart", {
          productContext: product.id,
          productId: product.id,
          productName: product.name,
          cartItems: SerenityLifecycle.normalizeCartItems(updatedCart),
          cartValue: SerenityCart.getTotal(),
          captureContext: "cross_sell_add_to_cart",
        });
        btn.textContent = "✓ Added";
        btn.classList.add("!bg-green-600", "!text-white");
        setTimeout(() => {
          btn.textContent = "Add";
          btn.classList.remove("!bg-green-600", "!text-white");
        }, 1500);
      });
    });
  }

  // ---------------------------------------------------------------------------
  // Cart icon click → go to checkout
  // ---------------------------------------------------------------------------
  function initCartIcon() {
    document.querySelectorAll("[data-cart-link]").forEach(el => {
      el.addEventListener("click", () => {
        // Navigate relative to current page
        const depth = window.location.pathname.split("/").filter(Boolean).length;
        const prefix = depth > 1 ? "../" : "";
        window.location.href = prefix + "checkout/code.html";
      });
    });
  }

  // ---------------------------------------------------------------------------
  // Init: run on every page
  // ---------------------------------------------------------------------------
  function init() {
    updateCartBadge();
    initCartIcon();
    initProductPage();
  }

  // Auto-init when DOM is ready
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  // Public API
  return { getCart, addItem, removeItem, updateQty, clearCart, getTotal, getItemCount, updateCartBadge };
})();
