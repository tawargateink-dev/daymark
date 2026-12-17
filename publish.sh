#!/usr/bin/env bash
# Finish publishing: GitHub repo + Vercel website.
# First log in once each (these open your browser):
#   gh auth login
#   vercel login
set -euo pipefail
cd "$(dirname "$0")"

echo "1/2 Publishing code to GitHub..."
if ! gh auth status >/dev/null 2>&1; then
  echo "GitHub login needed. Run: gh auth login"
  exit 1
fi
gh repo create tawargateink-dev/daymark --public --source=. --remote=origin --push \
  || git push -u origin main

echo ""
echo "2/2 Deploying the landing page to Vercel..."
if ! vercel whoami >/dev/null 2>&1; then
  echo "Vercel login needed. Run: vercel login"
  exit 1
fi
vercel --prod --yes

echo ""
echo "Done. Your site URL is printed above."
echo "Remember: edit landing/config.js first for your Pro payment link, then push again."
