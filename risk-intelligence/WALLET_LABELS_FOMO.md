# Wallet labels + FOMO discovery (draft V0.1)
Labels are independent and can stack. SMART MONEY is exclusively reserved for approved Nexora wallet-quality evidence. WHALE is a provisional $100k verified liquid portfolio threshold (exclude illiquid inflated balances); INFLUENCER requires public creator evidence and confirmed wallet ownership plus provisional 1k follower threshold; FOMO requires public handle/address mapping and verified official profile URL. Third-party labels are discovery leads, not proof. Unknown or stale evidence produces no label. No label changes wallet score. Never infer personal identities or expose nonpublic profiles.

## Sources
- OKX Onchain OS leaderboard: https://web3.okx.com/onchainos/dev-docs/market/market-signal-leaderboard-list ; verify supported networks and credentials. KOL=1, Smart Money=3, Whale=4.
- Independent FOMO data provider: https://fomoapi.io/ (not official; assess terms, consent, accuracy and pricing before integrating). Verify public wallet mapping and transactions on-chain; do not invent profile URLs.
- FOMO official referral docs: https://help.fomo.family/en/articles/15171268-how-referral-codes-and-fee-discounts-work
- FOMO terms: https://fomo.family/terms section 8.3(e): obtain written authorization where required for promotional sites using FOMO branding/name; disclose compensation. Apply through https://fomo.family/affiliates.
 
## UI
Display SMART MONEY / WHALE / INFLUENCER / FOMO in wallet card, detail panel and optional filters. Keep the verified influencer profile link separate from Nexora's own affiliate link. Do not use the influencer's /r/ link as Nexora's referral. Referral remains disabled until owner supplies actual link and relevant authorization is verified. No redirect trick or promise of attribution. Users choose whether to open profile or join through Nexora. Track aggregate clicks separately from conversions confirmed by FOMO.
 
## Status
Pure classifier in wallet-labels.mjs; not connected to site, API, production or actual accounts. Provisional thresholds are configurable. API keys server-side only. No external calls or scraping in this module. Before enabling, add automated tests, verify API terms and chain coverage, and implement data adapters and UI. Existing scripts/fomo.py has FOMO_URL and FOMO_HANDLE unset at inspection; do not guess owner code.
