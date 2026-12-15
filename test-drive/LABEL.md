# LABEL — test-drive

**Address:** /test-drive/
**What this folder holds:** P04 — the Deal Desk Test-Drive offer page: the $99 one-time product purchase page for Carbon's Offer #5 (Automated Deal Desk plan, Dec 12, 2026, Section 5). The buyer pastes ONE contract and gets back a full Deal Card (Deal Summary, Pricing, Redlines, Risk Score 0–100 with top 3 risks, Next Steps). Copy is Carbon's definition; price $99 shown plainly, no discounts.

**Status:** BUILT Dec 15, 2026 on branch `claude/test-drive-offer-2026-12-15` — NOT deployed, awaiting Lucky's deploy ruling. Checkout is NOT wired: the Stripe connector sign-in has lapsed, so no live payment link exists; the buy-button markup is held in a comment on the page (the site's held-CTA pattern) and the page states plainly that checkout opens at launch. Fulfillment (the T-15 intake endpoint, /api/deals/intake) is a later build step in Carbon's plan and is not part of this page.

Rule (Code Labeling System): this label is updated in the same change as anything in this folder. Every change is recorded in the site CHANGELOG.md, and the CODE-MAP.md entry is updated in the same move.
