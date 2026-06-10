# Live PayPal Render Activation Packet — 2026-06-09

Purpose: exact manual steps to flip Serenity Research Labs production from PayPal sandbox to live checkout when Hermes lacks valid Render API access.

Production service:
- Render service: Serenity-website-1
- Service ID: srv-d79f89ruibrs73c5vkh0
- Production domain: https://serenityresearchlabs.com

Current verified production state:
- /api/config returns paymentProvider=paypal
- /api/config returns paypal.environment=sandbox
- /api/config says sandboxOnlyUntilApproval=true
- /api/readiness returns HTTP 200
- Meta events remain disabled/review-only

Required Render environment variables:

PAYMENT_PROVIDER=paypal
PAYPAL_ENV=live
PAYPAL_LIVE_ENABLED=true
PAYPAL_CLIENT_ID=<PayPal LIVE app client ID>
PAYPAL_CLIENT_SECRET=<PayPal LIVE app secret>
PAYPAL_WEBHOOK_ID=<PayPal LIVE webhook ID for production webhook endpoint>
PAYMENT_PROVIDER_STATUS=PayPal live checkout is enabled for approved live transactions. Backup manual payment rails are handled privately by support if checkout fails.

Production webhook endpoint to register in PayPal:
https://serenityresearchlabs.com/api/paypal/webhook

Recommended PayPal webhook events:
- CHECKOUT.ORDER.APPROVED
- PAYMENT.CAPTURE.COMPLETED
- PAYMENT.CAPTURE.DENIED
- PAYMENT.CAPTURE.REFUNDED
- PAYMENT.CAPTURE.REVERSED

Do not expose these publicly:
- Venmo @Joshua-Lemos-4
- Zelle 916-410-6016

Verification after Render env update/redeploy:
1. Open https://serenityresearchlabs.com/api/config
2. Confirm paypal.environment=live
3. Confirm sandboxOnlyUntilApproval=false or absent
4. Open https://serenityresearchlabs.com/api/readiness
5. Confirm PayPal client ID, secret, and webhook ID are set
6. Start a checkout order only if Joshua accepts live transaction risk
7. Do not capture/refund test money unless explicitly approved

Blockers found by Hermes on 2026-06-09:
- Render API token in other_credentials.txt returns 401 Unauthorized
- No RENDER_API_KEY or RENDER_TOKEN is loaded into the serenity-local runtime
- paypal_live_credentials.txt contains a live secret/password-like value, but no usable PayPal live client ID or webhook ID was detected
