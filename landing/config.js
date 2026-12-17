/*
 * EDIT THIS FILE ONLY.
 * Replace the PLACEHOLDER values with your real links, then save.
 * No code changes needed anywhere else.
 */
window.DAYMARK_CONFIG = {
  // Your Gumroad product page (works from Morocco, no Stripe needed).
  buyPro: "PLACEHOLDER_BUY_PRO_URL",

  // Free download: your GitHub repo URL, or a ZIP on Gumroad with price $0.
  buyFree: "https://github.com/tawargateink-dev/daymark",

  // Source code link (GitHub repo).
  github: "https://github.com/tawargateink-dev/daymark",

  // Optional: a demo video URL (YouTube unlisted works well).
  demoVideo: "PLACEHOLDER_DEMO_VIDEO_URL",

  // Optional: contact email for support questions.
  email: "PLACEHOLDER_SUPPORT_EMAIL",

  // Manual-payment fallback page for customers who can't pay by card.
  // Until buyPro is set, the site's "Get Pro" buttons point here automatically.
  manualOrder: "order.html",

  // Fill in only the methods you actually accept. Any method still showing a
  // PLACEHOLDER value is hidden automatically on the order page.
  manual: {
    paypal: "PLACEHOLDER_PAYPAL_EMAIL_OR_LINK",
    bankName: "PLACEHOLDER_BANK_NAME",
    bankAccount: "PLACEHOLDER_BANK_ACCOUNT",
    bankRib: "PLACEHOLDER_RIB",
    cashPlus: "PLACEHOLDER_CASH_PLUS_NUMBER",
    usdt: "PLACEHOLDER_USDT_ADDRESS",
    whatsapp: "PLACEHOLDER_WHATSAPP_NUMBER"
  }
};
