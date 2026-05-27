(function () {
  const button = document.getElementById("add-to-cart-btn");
  if (!button) return;

  const stateFromQuery = (() => {
    try {
      const value = new URLSearchParams(window.location.search).get("interest_state");
      return value ? value.toLowerCase() : "";
    } catch (_) {
      return "";
    }
  })();

  const state = (stateFromQuery || button.dataset.interestState || "in_stock")
    .toLowerCase()
    .replace(/-/g, "_");

  if (!["preorder", "back_in_stock", "sold_out"].includes(state)) return;

  const captureType = state === "preorder" ? "preorder" : "back_in_stock";
  const product = {
    productId: button.dataset.productId || "",
    productName: button.dataset.productName || document.title || "",
    productDesc: button.dataset.productDesc || "",
    productPrice: button.dataset.productPrice || "",
    promoCode: window.SERENITY_PROMO_CODE || "SERENITY10",
  };

  function getQueryParam(name) {
    try {
      return new URLSearchParams(window.location.search).get(name) || "";
    } catch (_) {
      return "";
    }
  }

  const AFFILIATE_ATTRIBUTION_KEY = "serenity_affiliate_attribution";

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

  function getAttributionPayload() {
    return {
      source: window.location.pathname,
      sourceTag: `product_detail_${captureType}`,
      landingPath: `${window.location.pathname}${window.location.search}`,
      pageTitle: document.title || "",
      referrer: document.referrer || "",
      utmSource: getQueryParam("utm_source"),
      utmMedium: getQueryParam("utm_medium"),
      utmCampaign: getQueryParam("utm_campaign"),
      utmContent: getQueryParam("utm_content"),
      utmTerm: getQueryParam("utm_term"),
      ...getAffiliateAttributionPayload(),
    };
  }

  function smsConsentText() {
    return captureType === "preorder"
      ? "Text me recurring preorder updates, availability alerts, and Serenity Research Labs offers. Consent is not required to purchase. Msg/data rates may apply. Reply STOP to opt out."
      : "Text me recurring back-in-stock alerts, availability updates, and Serenity Research Labs offers. Consent is not required to purchase. Msg/data rates may apply. Reply STOP to opt out.";
  }

  function createModal() {
    const overlay = document.createElement("div");
    overlay.id = "interest-capture-overlay";
    overlay.className = "fixed inset-0 z-[110] bg-black/70 p-4 hidden items-center justify-center";
    overlay.innerHTML = `
      <div class="w-full max-w-xl rounded-2xl bg-white shadow-2xl overflow-hidden">
        <div class="flex items-start justify-between gap-4 px-6 py-5 border-b border-slate-100">
          <div>
            <p class="text-[10px] font-black uppercase tracking-[0.25em] text-slate-500">${captureType === "preorder" ? "Preorder Access" : "Availability Alert"}</p>
            <h3 class="text-2xl font-bold tracking-tight text-slate-900 mt-2">${captureType === "preorder" ? `Reserve ${product.productName}` : `Get notified when ${product.productName} is back`}</h3>
            <p class="text-sm text-slate-500 mt-2">${captureType === "preorder" ? "Drop your email and we’ll follow up with preorder timing, inventory updates, and your unlock code. Phone is optional for SMS alerts." : "Join the waitlist with your email and we’ll send the second this product is back in stock, plus any promo or research update tied to this drop. Phone is optional for SMS alerts."}</p>
          </div>
          <button type="button" data-interest-close class="text-slate-400 hover:text-slate-700 text-2xl leading-none">&times;</button>
        </div>
        <form id="interest-capture-form" class="px-6 py-6 space-y-4">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <label class="block">
              <span class="text-[10px] font-black uppercase tracking-[0.2em] text-slate-500">Name</span>
              <input name="name" class="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="Your name" />
            </label>
            <label class="block">
              <span class="text-[10px] font-black uppercase tracking-[0.2em] text-slate-500">Quantity</span>
              <select name="quantityIntent" class="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500">
                <option value="1">1 unit</option>
                <option value="2">2 units</option>
                <option value="3_plus">3+ units</option>
              </select>
            </label>
          </div>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <label class="block">
              <span class="text-[10px] font-black uppercase tracking-[0.2em] text-slate-500">Email</span>
              <input type="email" name="email" required class="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="researcher@email.com" />
            </label>
            <label class="block">
              <span class="text-[10px] font-black uppercase tracking-[0.2em] text-slate-500">Phone</span>
              <input type="tel" name="phone" class="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="(555) 555-5555" />
            </label>
          </div>
          <label class="flex items-start gap-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-4">
            <input type="checkbox" name="emailConsent" class="mt-1 h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500" />
            <span class="text-xs leading-relaxed text-slate-600">Email me documentation, availability, and Serenity Research Labs updates for this product. I can unsubscribe any time.</span>
          </label>
          <label class="flex items-start gap-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-4">
            <input type="checkbox" name="smsConsent" class="mt-1 h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500" />
            <span class="text-xs leading-relaxed text-slate-600">${smsConsentText()}</span>
          </label>
          <div class="rounded-xl bg-slate-50 px-4 py-3 text-xs text-slate-500">
            Email is required for preorder/restock updates. SMS is optional and only sent when you add a phone number and check the consent box.
          </div>
          <div id="interest-capture-error" class="hidden rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"></div>
          <div id="interest-capture-success" class="hidden rounded-xl border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700"></div>
          <button type="submit" id="interest-capture-submit" class="w-full rounded-xl bg-slate-900 px-4 py-4 text-sm font-black uppercase tracking-[0.2em] text-white hover:opacity-90">${captureType === "preorder" ? "Join preorder list" : "Join back-in-stock list"}</button>
        </form>
      </div>
    `;
    document.body.appendChild(overlay);
    return overlay;
  }

  const overlay = createModal();
  const form = overlay.querySelector("#interest-capture-form");
  const errorBox = overlay.querySelector("#interest-capture-error");
  const successBox = overlay.querySelector("#interest-capture-success");
  const submitButton = overlay.querySelector("#interest-capture-submit");

  function openModal() {
    overlay.classList.remove("hidden");
    overlay.classList.add("flex");
    document.body.style.overflow = "hidden";
  }

  function closeModal() {
    overlay.classList.add("hidden");
    overlay.classList.remove("flex");
    document.body.style.overflow = "";
  }

  overlay.addEventListener("click", (event) => {
    if (event.target === overlay || event.target.closest("[data-interest-close]")) {
      closeModal();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !overlay.classList.contains("hidden")) closeModal();
  });

  const helper = document.createElement("div");
  helper.className = "mb-4 rounded-2xl border border-amber-200 bg-amber-50 px-4 py-4";
  helper.innerHTML = `
    <div class="flex items-start gap-3">
      <span class="material-symbols-outlined text-amber-600">notifications_active</span>
      <div>
        <p class="text-[10px] font-black uppercase tracking-[0.2em] text-amber-700">${captureType === "preorder" ? "Preorder mode" : "Sold out / waitlist mode"}</p>
        <p class="mt-1 text-sm text-amber-900">${captureType === "preorder" ? "This product is currently taking preorder interest. Customers can claim updates and promo access here." : "This product is sold out right now. Customers can join the back-in-stock list for restock alerts and promos."}</p>
      </div>
    </div>
  `;
  button.insertAdjacentElement("afterend", helper);

  button.textContent = captureType === "preorder" ? "Reserve preorder access" : "Join back-in-stock list";
  button.classList.remove("hover:brightness-110");
  button.dataset.captureType = captureType;
  button.addEventListener("click", (event) => {
    event.preventDefault();
    event.stopPropagation();
    openModal();
  }, true);

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorBox.classList.add("hidden");
    successBox.classList.add("hidden");
    submitButton.disabled = true;
    submitButton.textContent = "Saving…";

    const formData = new FormData(form);
    const payload = {
      ...product,
      ...getAttributionPayload(),
      captureType,
      captureContext: `product_detail_${captureType}`,
      name: String(formData.get("name") || "").trim(),
      email: String(formData.get("email") || "").trim(),
      phone: String(formData.get("phone") || "").trim(),
      quantityIntent: String(formData.get("quantityIntent") || "1"),
      emailConsent: formData.get("emailConsent") === "on",
      emailConsentText: "Email me documentation, availability, and Serenity Research Labs updates for this product. I can unsubscribe any time.",
      emailConsentSource: window.location.pathname,
      smsConsent: formData.get("smsConsent") === "on",
      smsConsentText: smsConsentText(),
      smsConsentSource: window.location.pathname,
    };

    try {
      const response = await fetch("/api/interest-capture", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok || data.error) throw new Error(data.error || "Could not save interest");

      successBox.textContent = data.message || "Saved.";
      successBox.classList.remove("hidden");
      form.reset();
      setTimeout(() => closeModal(), 1200);
    } catch (error) {
      errorBox.textContent = error.message || "Something went wrong. Try again.";
      errorBox.classList.remove("hidden");
    } finally {
      submitButton.disabled = false;
      submitButton.textContent = captureType === "preorder" ? "Join preorder list" : "Join back-in-stock list";
    }
  });
})();
