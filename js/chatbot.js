// Serenity Research Labs - Customer-Focused Research Catalog Advisor
(function() {
  function escapeHtml(str) {
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(str));
    return div.innerHTML;
  }

  const ACTIONS = {
    catalog: { label: "Browse Catalog", link: "../products_page/code.html" },
    coa: { label: "Review COAs", link: "../coa/index.html" },
    faq: { label: "Shipping & FAQ", link: "../faq_page/code.html" },
    sms: { label: "Unlock SMS Offer", link: "../products_page/code.html#serenity-lead-capture" }
  };

  const RESPONSES = {
    "analytical": {
      title: "Analytical Pathway Research",
      text: "Start here for GLP-1/GIP/glucagon-related research models. Compare potency, receptor pathway focus, vial size, and documentation before selecting a product page.",
      recs: [
        { name: "Semaglutide", desc: "GLP-1 receptor research compound. Good first page for GLP-1 pathway work and pricing comparison.", price: "$69.99", link: "../product_detail_semaglutide/code.html" },
        { name: "Tirzepatide", desc: "Dual GIP/GLP-1 pathway research compound with dedicated product documentation.", price: "$79.99", link: "../product_detail_tirzepatide/code.html" },
        { name: "GLP-3RT", desc: "Triple-agonist research profile for GLP-1R, GIPR, and GCGR pathway study models.", price: "$79.99", link: "../product_detail_retatrutide/code.html" }
      ],
      actions: [ACTIONS.catalog, ACTIONS.coa]
    },
    "repair": {
      title: "Recovery / Tissue Model Research",
      text: "For visitors comparing BPC/TB research routes, the best next step is the blend page plus COA review. This is research-use guidance only, not human-use advice.",
      recs: [
        { name: "BPC-157 / TB-500", desc: "Combined research blend page for common tissue-model study interest. Opens pricing, documentation context, and purchase path.", price: "$69.99", link: "../product_detail_bpc_tb500/code.html" },
        { name: "BPC-157", desc: "Standalone BPC-157 product profile for narrower documentation record comparison.", price: "$44.99", link: "../product_detail_bpc_157/code.html" },
        { name: "TB-500", desc: "Standalone TB-500 product profile for actin/cell-migration research context.", price: "$49.99", link: "../product_detail_tb500/code.html" }
      ],
      actions: [ACTIONS.catalog, ACTIONS.coa]
    },
    "cosmetic": {
      title: "Copper Peptide / Matrix Research",
      text: "For GHK-Cu or matrix-remodeling research interest, review the dedicated page and batch documentation first. Keep all use strictly laboratory research only.",
      recs: [
        { name: "GHK-Cu", desc: "Copper-binding tripeptide research page with 50mg vial context and documentation path.", price: "$39.99", link: "../product_detail_ghkcu/code.html" },
        { name: "GHK-Cu", desc: "Copper peptide research compound for extracellular-matrix and copper-peptide literature review.", price: "$39.99", link: "../product_detail_ghkcu/code.html" }
      ],
      actions: [ACTIONS.catalog, ACTIONS.coa]
    },
    "energy": {
      title: "Cellular / NAD+ Research",
      text: "For cellular research models, open the NAD+ page and verify documentation before checkout intent. The assistant will not provide documentation or human-use instructions.",
      recs: [
        { name: "NAD+", desc: "500mg lyophilized research compound page for cellular and analytical research workflows.", price: "$49.99", link: "../product_detail_nad_plus/code.html" }
      ],
      actions: [ACTIONS.catalog, ACTIONS.coa]
    },
    "shipping": {
      title: "Shipping + Order Confidence",
      text: "Open the Shipping & FAQ page for current fulfillment policy. Product pages and checkout collect intent; if live payment credentials are not active, follow-up payment instructions are handled manually.",
      recs: [],
      actions: [ACTIONS.faq, ACTIONS.catalog]
    },
    "payment": {
      title: "Checkout Status",
      text: "If card checkout is unavailable, Serenity captures checkout intent and follows up with compliant manual payment instructions. Do not send payment info in chat.",
      recs: [],
      actions: [ACTIONS.catalog, ACTIONS.faq]
    },
    "coa": {
      title: "Purity + COA Check",
      text: "Best conversion path: verify the compound page, review available COA documentation, then continue to checkout only if the research-use disclaimer fits your lab need.",
      recs: [],
      actions: [ACTIONS.coa, ACTIONS.catalog]
    },
    "discount": {
      title: "Private SMS Offer",
      text: "The private 10% offer is only for owned opt-in channels. Add your phone with explicit SMS consent when prompted; do not use public coupon scraping or third-party codes.",
      recs: [],
      actions: [ACTIONS.sms, ACTIONS.catalog]
    },
    "human_use": {
      title: "Research-Use Boundary",
      text: "I can help compare product pages, documentation, pricing, and checkout steps. I cannot provide documentation, cycle guidance, non-consumption restriction instructions, medical advice, or human/animal-use recommendations.",
      recs: [],
      actions: [ACTIONS.catalog, ACTIONS.faq]
    },
    "default": {
      title: "Serenity Product Guide",
      text: "Tell me the research category and I will route you to the strongest product page, COA path, and checkout next step. I can help with catalog navigation, shipping policy, COAs, and the private SMS offer.",
      recs: [],
      actions: [ACTIONS.catalog, ACTIONS.coa, ACTIONS.faq]
    }
  };

  function matchResponse(input) {
    const lower = input.toLowerCase();
    if (lower.includes("dose") || lower.includes("dosage") || lower.includes("inject") || lower.includes("take") || lower.includes("cycle") || lower.includes("side effect") || lower.includes("human") || lower.includes("rat dose") || lower.includes("use this")) return RESPONSES.human_use;
    if (lower.includes("bpc") || lower.includes("tb") || lower.includes("157") || lower.includes("500") || lower.includes("repair") || lower.includes("recovery") || lower.includes("tissue") || lower.includes("injury")) return RESPONSES.repair;
    if (lower.includes("sema") || lower.includes("tirz") || lower.includes("reta") || lower.includes("glp") || lower.includes("gip") || lower.includes("analytical") || lower.includes("weight") || lower.includes("fat")) return RESPONSES.analytical;
    if (lower.includes("ghk") || lower.includes("copper") || lower.includes("skin") || lower.includes("hair") || lower.includes("matrix") || lower.includes("collagen") || lower.includes("glow")) return RESPONSES.cosmetic;
    if (lower.includes("nad") || lower.includes("cellular") || lower.includes("mitochond") || lower.includes("energy")) return RESPONSES.energy;
    if (lower.includes("ship") || lower.includes("deliver") || lower.includes("tracking") || lower.includes("arrival")) return RESPONSES.shipping;
    if (lower.includes("payment") || lower.includes("pay") || lower.includes("card") || lower.includes("crypto") || lower.includes("checkout")) return RESPONSES.payment;
    if (lower.includes("coa") || lower.includes("certificate") || lower.includes("test") || lower.includes("purity") || lower.includes("hplc") || lower.includes("lab")) return RESPONSES.coa;
    if (lower.includes("promo") || lower.includes("code") || lower.includes("discount") || lower.includes("coupon") || lower.includes("sms")) return RESPONSES.discount;
    return RESPONSES.default;
  }

  function createWidget() {
    const style = document.createElement('style');
    style.textContent = `
      #srl-chat-toggle { position:fixed; bottom:24px; right:24px; z-index:9999; width:62px; height:62px; border-radius:50%; background:#0a84ff; border:none; cursor:pointer; box-shadow:0 12px 34px rgba(10,132,255,0.36); display:flex; align-items:center; justify-content:center; transition:all .2s; }
      #srl-chat-toggle:hover { transform:scale(1.06); box-shadow:0 16px 40px rgba(10,132,255,0.44); }
      #srl-chat-toggle .icon { color:white; font-size:28px; }
      #srl-chat-panel { position:fixed; bottom:100px; right:24px; z-index:9998; width:min(410px, calc(100vw - 32px)); max-height:min(620px, calc(100vh - 128px)); background:#0a0a0c; border:1px solid rgba(255,255,255,.10); border-radius:22px; box-shadow:0 24px 80px rgba(0,0,0,0.42); display:none; flex-direction:column; overflow:hidden; font-family:'Inter',system-ui,sans-serif; }
      #srl-chat-panel.open { display:flex; animation:srlSlideUp .22s ease; }
      @keyframes srlSlideUp { from { opacity:0; transform:translateY(16px); } to { opacity:1; transform:translateY(0); } }
      #srl-chat-header { padding:18px 20px; background:linear-gradient(135deg,#111827,#0a84ff); }
      #srl-chat-header h3 { color:white; font-size:16px; font-weight:850; margin:0 0 5px; letter-spacing:-0.03em; }
      #srl-chat-header p { color:rgba(255,255,255,.74); font-size:10px; margin:0; text-transform:uppercase; letter-spacing:.13em; font-weight:700; }
      #srl-chat-body { flex:1; overflow-y:auto; padding:16px; max-height:430px; }
      #srl-chat-body::-webkit-scrollbar { width:4px; } #srl-chat-body::-webkit-scrollbar-thumb { background:#334155; border-radius:4px; }
      .srl-msg { margin-bottom:12px; } .srl-msg.bot .bubble { background:#151922; color:#d6deea; padding:13px 15px; border-radius:15px 15px 15px 5px; font-size:13px; line-height:1.55; border:1px solid rgba(255,255,255,.06); }
      .srl-msg.user .bubble { background:#0a84ff; color:white; padding:10px 14px; border-radius:14px 14px 5px 14px; font-size:13px; line-height:1.45; margin-left:44px; }
      .srl-rec { background:#151922; border:1px solid rgba(255,255,255,.07); border-radius:14px; padding:12px; margin-top:8px; }
      .srl-rec h4 { color:white; font-size:14px; font-weight:800; margin:0 0 4px; padding-right:64px; } .srl-rec p { color:#97a3b6; font-size:11px; margin:0 0 10px; line-height:1.45; } .srl-rec a, .srl-action { display:inline-flex; align-items:center; justify-content:center; background:#0a84ff; color:white; text-decoration:none; padding:7px 13px; border-radius:999px; font-size:10px; font-weight:800; text-transform:uppercase; letter-spacing:.05em; } .srl-rec a:hover, .srl-action:hover { background:#0071e3; }
      .srl-rec .price { color:#a3c9ff; font-weight:800; font-size:13px; float:right; margin-top:-21px; }
      .srl-actions { display:flex; flex-wrap:wrap; gap:7px; margin-top:9px; } .srl-actions .srl-action:nth-child(n+2) { background:rgba(255,255,255,.08); color:#dbeafe; } .srl-actions .srl-action:nth-child(n+2):hover { background:rgba(255,255,255,.14); }
      .srl-pills { display:flex; flex-wrap:wrap; gap:7px; margin-top:10px; } .srl-pill { background:rgba(10,132,255,.14); color:#acd2ff; border:1px solid rgba(10,132,255,.28); padding:7px 12px; border-radius:999px; font-size:10px; font-weight:800; cursor:pointer; transition:all .15s; text-transform:uppercase; letter-spacing:.04em; } .srl-pill:hover { background:rgba(10,132,255,.28); color:white; }
      #srl-chat-input-wrap { padding:12px 14px; border-top:1px solid rgba(255,255,255,.07); display:flex; gap:8px; background:#0d1117; }
      #srl-chat-input { flex:1; background:#151922; border:1px solid rgba(255,255,255,.11); border-radius:12px; padding:11px 12px; color:white; font-size:13px; font-family:'Inter',system-ui,sans-serif; outline:none; } #srl-chat-input::placeholder { color:#697386; } #srl-chat-input:focus { border-color:#0a84ff; }
      #srl-chat-send { background:#0a84ff; border:none; border-radius:12px; width:42px; cursor:pointer; display:flex; align-items:center; justify-content:center; } #srl-chat-send:hover { background:#0071e3; } #srl-chat-send .icon { color:white; font-size:18px; }
      .srl-disclaimer { font-size:9px; color:#697386; text-align:center; padding:9px 16px 12px; border-top:1px solid rgba(255,255,255,.05); background:#0d1117; }
      @media (max-width:480px) { #srl-chat-toggle { right:16px; bottom:18px; } #srl-chat-panel { right:16px; bottom:90px; } }
    `;
    document.head.appendChild(style);

    const toggle = document.createElement('button');
    toggle.id = 'srl-chat-toggle';
    toggle.setAttribute('aria-label', 'Open Serenity product guide');
    toggle.innerHTML = '<span class="material-symbols-outlined icon">support_agent</span>';
    document.body.appendChild(toggle);

    const panel = document.createElement('div');
    panel.id = 'srl-chat-panel';
    panel.innerHTML = `
      <div id="srl-chat-header"><h3>Product Guide</h3><p>Catalog • COAs • Checkout Help</p></div>
      <div id="srl-chat-body"></div>
      <div id="srl-chat-input-wrap"><input id="srl-chat-input" placeholder="Example: BPC, GLP-1, COA, shipping..." type="text"/><button id="srl-chat-send" aria-label="Send"><span class="material-symbols-outlined icon">send</span></button></div>
      <div class="srl-disclaimer">Research-use navigation only. No documentation, medical, non-consumption restriction, human-use, or animal-use guidance.</div>`;
    document.body.appendChild(panel);

    const body = document.getElementById('srl-chat-body');
    const input = document.getElementById('srl-chat-input');
    let isOpen = false;

    function addBotMessage(resp) {
      const msg = document.createElement('div');
      msg.className = 'srl-msg bot';
      let html = `<div class="bubble"><strong>${resp.title}</strong><br>${resp.text}`;
      if (resp.actions && resp.actions.length) html += `<div class="srl-actions">${resp.actions.map(a => `<a class="srl-action" href="${a.link}">${a.label}</a>`).join('')}</div>`;
      html += `</div>`;
      if (resp.recs && resp.recs.length) {
        resp.recs.forEach(function(r) { html += `<div class="srl-rec"><h4>${r.name}</h4><span class="price">${r.price}</span><p>${r.desc}</p><a href="${r.link}">View Product</a></div>`; });
      }
      msg.innerHTML = html;
      body.appendChild(msg);
      body.scrollTop = body.scrollHeight;
    }

    function addUserMessage(text) {
      const msg = document.createElement('div');
      msg.className = 'srl-msg user';
      msg.innerHTML = `<div class="bubble">${escapeHtml(text)}</div>`;
      body.appendChild(msg);
      body.scrollTop = body.scrollHeight;
    }

    function showWelcome() {
      body.innerHTML = '';
      const msg = document.createElement('div');
      msg.className = 'srl-msg bot';
      msg.innerHTML = `
        <div class="bubble"><strong>What are you trying to find?</strong><br>Pick a route and I will send you to the right product page, COA path, and checkout next step.</div>
        <div class="srl-pills">
          <span class="srl-pill" data-q="analytical">GLP-1 / Analytical</span>
          <span class="srl-pill" data-q="repair">BPC / TB</span>
          <span class="srl-pill" data-q="cosmetic">GHK-Cu</span>
          <span class="srl-pill" data-q="energy">NAD+</span>
          <span class="srl-pill" data-q="coa">COAs</span>
          <span class="srl-pill" data-q="discount">SMS Offer</span>
        </div>`;
      body.appendChild(msg);
      msg.querySelectorAll('.srl-pill').forEach(function(pill) {
        pill.addEventListener('click', function() {
          const key = this.getAttribute('data-q');
          addUserMessage(this.textContent);
          setTimeout(function() { addBotMessage(RESPONSES[key]); }, 250);
        });
      });
    }

    function handleSend() {
      const text = input.value.trim();
      if (!text) return;
      addUserMessage(text);
      input.value = '';
      setTimeout(function() { addBotMessage(matchResponse(text)); }, 300);
    }

    toggle.addEventListener('click', function() {
      isOpen = !isOpen;
      panel.classList.toggle('open', isOpen);
      if (isOpen && body.children.length === 0) showWelcome();
      toggle.innerHTML = isOpen ? '<span class="material-symbols-outlined icon">close</span>' : '<span class="material-symbols-outlined icon">support_agent</span>';
    });

    input.addEventListener('keydown', function(e) { if (e.key === 'Enter') handleSend(); });
    document.getElementById('srl-chat-send').addEventListener('click', handleSend);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', createWidget);
  else createWidget();
})();
