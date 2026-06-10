import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_ENV_VARS = {
    "DOMAIN",
    "FLASK_DEBUG",
    "FLASK_ENV",
    "FLASK_SECRET_KEY",
    "KLAVIYO_API_BASE",
    "KLAVIYO_BACK_IN_STOCK_LIST_ID",
    "KLAVIYO_DEFAULT_LIST_ID",
    "KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID",
    "KLAVIYO_PREORDER_LIST_ID",
    "KLAVIYO_PRIVATE_API_KEY",
    "KLAVIYO_PURCHASERS_LIST_ID",
    "KLAVIYO_REVISION",
    "KLAVIYO_SMS_LIST_ID",
    "MANUAL_PAYMENT_INSTRUCTIONS",
    "META_EVENT_MAP_ENABLED",
    "PAYMENT_PROVIDER",
    "PAYMENT_PROVIDER_STATUS",
    "PAYPAL_CLIENT_ID",
    "PAYPAL_CLIENT_SECRET",
    "PAYPAL_ENV",
    "PAYPAL_LIVE_ENABLED",
    "PAYPAL_LIVE_CREDENTIALS_VERIFIED",
    "PAYPAL_WEBHOOK_ID",
    "PORT",
    "PROMO_CODE",
    "PROMO_DISCOUNT_PERCENT",
    "RENDER_ACCESS_VERIFIED",
    "SERENITY_ADMIN_EXPORT_TOKEN",
    "SERENITY_BRAND_DARK_HEX",
    "SERENITY_BRAND_LIGHT_HEX",
    "SERENITY_BRAND_NAME",
    "SERENITY_BRAND_PRIMARY_HEX",
    "SERENITY_COMPLIANCE_FOOTER",
    "SERENITY_DOMAIN",
    "SERENITY_EVENTS_FILE",
    "SERENITY_FROM_EMAIL",
    "SERENITY_FROM_NAME",
    "SERENITY_INDUSTRY",
    "SERENITY_INTEREST_FILE",
    "SERENITY_LEADS_FILE",
    "SERENITY_REPLY_TO_EMAIL",
    "SERENITY_SUPPORT_EMAIL",
    "SERENITY_SUPPORT_PHONE",
    "STRIPE_PUBLISHABLE_KEY",
    "STRIPE_SECRET_KEY",
    "STRIPE_WEBHOOK_SECRET",
}

EXPECTED_ROUTES = {
    ("/", ("GET",)),
    ("/<path:path>", ("GET",)),
    ("/api/lifecycle-event", ("POST",)),
    ("/api/readiness", ("GET",)),
    ("/api/admin/lifecycle-export", ("GET",)),
    ("/api/verify-age", ("POST",)),
    ("/api/age-status", ("GET",)),
    ("/api/lead-capture", ("GET", "POST")),
    ("/api/interest-capture", ("POST",)),
    ("/api/config", ("GET",)),
    ("/api/meta-event-map", ("GET",)),
    ("/api/manual-checkout-intent", ("POST",)),
    ("/api/create-paypal-order", ("POST",)),
    ("/api/capture-paypal-order", ("POST",)),
    ("/api/paypal/webhook", ("POST",)),
    ("/api/create-payment-intent", ("POST",)),
    ("/api/payment-status/<payment_intent_id>", ("GET",)),
    ("/api/webhook", ("POST",)),
}

EXPECTED_RENDER_VARS = {
    "DOMAIN",
    "FLASK_DEBUG",
    "KLAVIYO_BACK_IN_STOCK_LIST_ID",
    "KLAVIYO_DEFAULT_LIST_ID",
    "KLAVIYO_FLOW_ABANDONED_CHECKOUT_ID",
    "KLAVIYO_FLOW_POST_PURCHASE_ID",
    "KLAVIYO_FLOW_PREORDER_CONFIRMATION_ID",
    "KLAVIYO_FLOW_PROMO_UNLOCK_ID",
    "KLAVIYO_FLOW_RESTOCK_BACK_IN_STOCK_ID",
    "KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID",
    "KLAVIYO_PREORDER_LIST_ID",
    "KLAVIYO_PRIVATE_API_KEY",
    "KLAVIYO_PUBLIC_API_KEY",
    "KLAVIYO_PURCHASERS_LIST_ID",
    "KLAVIYO_SMS_LIST_ID",
    "MANUAL_PAYMENT_INSTRUCTIONS",
    "PAYMENT_PROVIDER",
    "PAYMENT_PROVIDER_STATUS",
    "PAYPAL_CLIENT_ID",
    "PAYPAL_CLIENT_SECRET",
    "PAYPAL_ENV",
    "PAYPAL_LIVE_ENABLED",
    "PAYPAL_LIVE_CREDENTIALS_VERIFIED",
    "PAYPAL_WEBHOOK_ID",
    "PROMO_CODE",
    "PROMO_DISCOUNT_PERCENT",
    "PYTHON_VERSION",
    "RENDER_ACCESS_VERIFIED",
    "SERENITY_ADMIN_EXPORT_TOKEN",
    "SERENITY_BRAND_DARK_HEX",
    "SERENITY_BRAND_LIGHT_HEX",
    "SERENITY_BRAND_NAME",
    "SERENITY_BRAND_PRIMARY_HEX",
    "SERENITY_COMPLIANCE_FOOTER",
    "SERENITY_DOMAIN",
    "SERENITY_EVENTS_FILE",
    "SERENITY_FROM_EMAIL",
    "SERENITY_FROM_NAME",
    "SERENITY_INDUSTRY",
    "SERENITY_INTEREST_FILE",
    "SERENITY_LEADS_FILE",
    "SERENITY_REPLY_TO_EMAIL",
    "SERENITY_SUPPORT_EMAIL",
    "SERENITY_SUPPORT_PHONE",
    "STRIPE_PUBLISHABLE_KEY",
    "STRIPE_SECRET_KEY",
    "STRIPE_WEBHOOK_SECRET",
}

SYNC_FALSE_VARS = {
    "DOMAIN",
    "KLAVIYO_BACK_IN_STOCK_LIST_ID",
    "KLAVIYO_DEFAULT_LIST_ID",
    "KLAVIYO_FLOW_ABANDONED_CHECKOUT_ID",
    "KLAVIYO_FLOW_POST_PURCHASE_ID",
    "KLAVIYO_FLOW_PREORDER_CONFIRMATION_ID",
    "KLAVIYO_FLOW_PROMO_UNLOCK_ID",
    "KLAVIYO_FLOW_RESTOCK_BACK_IN_STOCK_ID",
    "KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID",
    "KLAVIYO_PREORDER_LIST_ID",
    "KLAVIYO_PRIVATE_API_KEY",
    "KLAVIYO_PUBLIC_API_KEY",
    "KLAVIYO_PURCHASERS_LIST_ID",
    "KLAVIYO_SMS_LIST_ID",
    "PAYPAL_CLIENT_ID",
    "PAYPAL_CLIENT_SECRET",
    "PAYPAL_WEBHOOK_ID",
    "SERENITY_ADMIN_EXPORT_TOKEN",
    "STRIPE_PUBLISHABLE_KEY",
    "STRIPE_SECRET_KEY",
    "STRIPE_WEBHOOK_SECRET",
}


def _parse_python(path):
    return ast.parse(path.read_text())


def _literal_arg(node):
    if isinstance(node, ast.Constant):
        return node.value
    return None


def _env_names_from_python(path):
    tree = _parse_python(path)
    names = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        is_getenv = isinstance(func, ast.Attribute) and func.attr == "getenv"
        is_environ_get = (
            isinstance(func, ast.Attribute)
            and func.attr == "get"
            and isinstance(func.value, ast.Attribute)
            and func.value.attr == "environ"
        )
        if (is_getenv or is_environ_get) and node.args:
            name = _literal_arg(node.args[0])
            if isinstance(name, str):
                names.add(name)
    return names


def _routes_from_server():
    tree = _parse_python(ROOT / "server.py")
    routes = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call):
                continue
            func = decorator.func
            if not (isinstance(func, ast.Attribute) and func.attr == "route"):
                continue
            route = _literal_arg(decorator.args[0]) if decorator.args else None
            methods = ("GET",)
            for keyword in decorator.keywords:
                if keyword.arg == "methods":
                    methods = tuple(ast.literal_eval(keyword.value))
            routes.add((route, tuple(sorted(methods))))
    return routes


def _render_env_vars():
    text = (ROOT / "render.yaml").read_text()
    env_vars = set()
    sync_false = set()
    current_key = None
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("- key:"):
            current_key = stripped.split(":", 1)[1].strip().strip('"')
            env_vars.add(current_key)
        elif stripped == "sync: false" and current_key:
            sync_false.add(current_key)
    return env_vars, sync_false


def test_documented_backend_env_contract_matches_runtime_usage():
    runtime_env = _env_names_from_python(ROOT / "server.py") | _env_names_from_python(ROOT / "serenity_lifecycle.py")
    assert runtime_env == EXPECTED_ENV_VARS


def test_backend_routes_match_documented_contract():
    assert _routes_from_server() == EXPECTED_ROUTES


def test_render_contract_keeps_required_env_vars_and_secrets_private():
    render_env, sync_false = _render_env_vars()
    assert render_env == EXPECTED_RENDER_VARS
    assert sync_false == SYNC_FALSE_VARS


def test_render_contract_uses_render_gunicorn_entrypoint_and_manual_payment_default():
    text = (ROOT / "render.yaml").read_text()
    assert "startCommand: gunicorn server:app --bind 0.0.0.0:$PORT" in text
    assert "runtime: python" in text
    assert 'key: PAYMENT_PROVIDER\n        value: "manual"' in text
    assert "PAYPAL_CLIENT_SECRET" in text
