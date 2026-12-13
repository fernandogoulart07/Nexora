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

## Public trader profiles and influencer convergence (V0.2 design)
- Primary action: OPEN FOMO PROFILE, using the verified public profile URL supplied by the platform or creator; never synthesize from a handle or use an invite URL as a profile link without verifying its destination. If unavailable, omit the action.
- Optional public links: X, BasedBot Thesis/public trader profile, CoinGecko public portfolio (self-reported, not proof of holdings), OKX trader profile, DeBank/explorer, and other creator-published URLs. Only render verified URLs on allowed provider domains; label self-reported portfolios separately from on-chain facts. Never disclose private wallet mappings or infer real-world identity. Store source, public evidence, observed_at, verification status and provider-specific profile ID for every association. Use chain + canonical address for wallet identity and a separately verified public trader_id to connect multiple wallets to a creator. Conflicting evidence => quarantine association. No link is better than an invented link.
- Provider discovery: https://www.okx.com/en-br/help/dex-market-user-guide-app (public KOL posts from FOMO, GMGN, pump and X, subject to holdings); https://docs.basedbot.app/community/thesis (opt-in public profile and leaderboard); https://support.coingecko.com/articles/1995919555-can-i-download-or-export-my-portfolio-transactions (public portfolio sharing); https://production.fomo.family/blog/guide/navigating-your-fomo-app (profile/trader discovery). Verify access, network coverage and terms before ingestion.
- Token detail: show verified influencer identities with current positions, last actual swap, net buys/sells in 1h/24h, entry price or FDV proxy, current position value, source and last update. Show mentions separately from purchases. Distinguish ACCUMULATING, HOLDING, DISTRIBUTING and EXITED. Unknown/stale data never becomes active support. Wallet transfer or airdrop does not count as a purchase.
- Influencer Convergence: count distinct verified public trader IDs, not wallets/accounts; group linked funding/coordination into a single independent cluster pending review. A token with two or more independent verified creators making recent paid net purchases and still holding can receive a social-convergence indicator. Show distinct creators, distinct independent clusters, independent APPROVED smart money, and overlap explicitly; never add these counts as if disjoint. An influencer alone does not become SMART MONEY. A social signal cannot bypass token safety or entry-timing filters. Coordinated promotions, suspicious trades, insider distribution and stale holdings remain risk flags. No minimum token count.
- Bubble Map: influencer nodes connect to approved token nodes only after confirmed on-chain positions; link each creator card to verified profiles. Social mentions may appear in a separate research tab, not active conviction edges. Show sales or exit history in audit, remove active edges after exit. Keep UI and scoring changes behind a feature flag and test in shadow mode.
- Referral: primary profile action must lead directly to the influencer, not a forced invite interstitial. Keep JOIN FOMO VIA NEXORA as separate optional disclosed action. Do not claim commissions from direct profile clicks unless FOMO confirms attribution support. Do not assume BasedBot or other platform referrals can be combined with profile links.

## V0.2 implementation (13/12/2026): global wallet identity, behind the `identidade_wallets` flag
Status: built and tested in a DEMO preview only. The flag is OFF in production (`scripts/features.py`). Nothing is real yet:
`data/wallet_identities.json` has zero records, so the real build shows no label, no photo and no FOMO button.

### Pieces (one source of metadata, one component)
- `risk-intelligence/identity-config.json`: thresholds, label expiry, allowed link and avatar domains, FOMO brand and
  referral settings (`brand_authorization_verified: false`, `referral.url: null`, `permission_verified: false`).
- `risk-intelligence/wallet-labels.mjs`: `walletLabels()` (unchanged contract, stricter) + `verifiedLinks()` + `walletIdentity()`.
- `risk-intelligence/convergence.mjs`: `tokenConvergence()`: people (trader_id / cluster), not wallets; paid, fresh and still
  held buys only; positive indicators only when the token is APPROVED by `filter.mjs` (otherwise listed as suppressed).
- `risk-intelligence/identity.test.mjs`: 18 tests. Run everything with `node --test risk-intelligence/*.test.mjs`.
- `scripts/identity_pack.mjs`: runs both on the build input. `scripts/wallet_identity.py` + `.js`: the site component
  (applied by `build_site.py` only when the flag is on). `scripts/pipeline/identity_sources.py`: server-side leads.

### UI review (13/12/2026, second pass)
- Bubble map: photos now load on every wallet/token view (lazy loader re-arms per render) and also in `lite` mode; with a
  verified identity the bubble label shows the `@handle` instead of the address (site graph, terminal map, token holder table).
- FOMO first: photo and `@handle` are links to the verified FOMO profile (new tab, no view change); the OPEN FOMO PROFILE
  button carries the official symbol + wordmark (`scripts/brand/`), larger, with a short hover sheen. No verified URL → no link.
- Mandy terminal: the right-hand WALLET PROFILE panel shows the identity block; on phones the identity cards scroll sideways.

### FOMO bubbles (13/12/2026; replaces the TOP 5 FOMO, removed at the owner's request)
- No FOMO ranking anywhere on the site. Pool (`NXID.fx`, built at build time): verified FOMO profiles (`FOMO` bit, not
  expired) of wallets **outside** the tracked 50, no cabal wallets, one wallet per person (trader id / handle), people who
  already have a tracked wallet excluded. Empty pool → nothing rendered.
- Each visit the browser picks up to `fomo.bubble_map_random` (identity-config, default 5) at random and places them in free
  spots among the TOP WALLETS bubbles (no number, no list). Tap → identity card with the verified FOMO profile button and the
  note "outside the Nexora Top 50 · picked at random · not a ranking".
- Mandy terminal: "FOMO bubbles" opens terminal map view `f` (FOMO hub, the map's FOMO traders shuffled, tokens held by the
  tracked ones). Tapping an outside trader asks "who is 0x…"; the answer only uses the verified record.
- Picks never change the Nexora Score, never enter the tracked 50 and never override the V3 filters.

### Registro de identidade (`data/wallet_identities.json` → `records[]`)
One record per chain + address. Every field is optional; a missing or stale field simply produces no label.
```
{
  "chain": "base", "address": "0x…",                         // canonical, lowercase
  "wallet_quality_status": "APPROVED", "wallet_quality_verified_at_ms": 0,   // SMART MONEY: V3 wallet filter result
  "portfolio_verified": true, "liquid_portfolio_usd": 0, "portfolio_verified_at_ms": 0,   // WHALE: on-chain liquid value
  "public_identity_verified": true, "identity_verified_at_ms": 0,             // wallet ownership proven publicly
  "association_status": "VERIFIED" | "CONFLICT",              // CONFLICT => quarantine, nothing shown
  "public_creator_verified": true, "public_followers": 0, "followers_observed_at_ms": 0, "followers_source": "x_api_v2",
  "trader_id": "fomo:handle",                                 // same person across wallets (counted once)
  "display_name": "…", "avatar_url": "https://pbs.twimg.com/…",   // only domains in identity-config avatar_domains
  "fomo_handle": "handle", "fomo_profile_url": "https://fomo.family/…", "fomo_wallet_match_verified": true,
  "links": [{"platform": "x", "url": "https://x.com/…", "verified": true, "verified_at_ms": 0}],
  "stats": {"verified": true, "observed_at_ms": 0, "realized_roi_pct": 0, "realized_pnl_usd": 0, "win_rate": 0,
            "closed_positions": 0, "source": "nexora_onchain"},
  "evidence": [{"kind": "…", "url": "…", "observed_at_ms": 0}]      // audit trail, not shown
}
```
- Labels expire `labels.max_evidence_age_hours` after their own evidence (24 h). The site re-checks the expiry in the browser.
- The FOMO profile URL is never built from a handle: the public profile URL format is not documented by FOMO. Invite links
  (`/r/…`) are never profile links. The influencer's referral never replaces Nexora's.
- Live positions for convergence go in `data/identity_positions.json` (`positions[]` with token, address, position
  {status ACCUMULATING|HOLDING|DISTRIBUTING|EXITED, paid_net_buy_usd, first_buy_ms, last_buy_ms, last_swap_ms,
  observed_at_ms, entry_valuation_usd, transfer_only, airdrop}, `tokens{}` with the V3 observation or status, `mentions{}`).
  It does not exist yet (needs the server, Fase B).

### Leads from third parties (server only; never labels)
`python3 scripts/pipeline/identity_sources.py --dry` lists the calls and the missing keys. Output: `data/identity_leads.json`.
| Source | Use | Environment variables |
|---|---|---|
| OKX Onchain OS leaderboard | discovery of KOL / smart money / whale addresses (Base chainIndex 8453; Robinhood/Elysium not confirmed) | `OKX_API_KEY`, `OKX_SECRET_KEY`, `OKX_API_PASSPHRASE` |
| DeBank Cloud | portfolio estimate of tracked wallets (Base `base`, Robinhood `hood`, Elysium `elysium`) | `DEBANK_ACCESS_KEY` |
| X API v2 | public follower count of a handle already linked to a wallet | `X_BEARER_TOKEN` |
| fomoapi.io (unofficial) | public FOMO profile data; FOMO-reported PnL is never ROI | `FOMOAPI_KEY`, `FOMOAPI_BASE_URL`, `FOMOAPI_AUTH_HEADER` |
BasedBot (basedbot.app, docs) refused automated reads (403); CoinGecko public portfolios are self-reported and are shown
as such. No key ever reaches the frontend or the repository.

### Before turning the flag on in production
1. Written authorization from FOMO Labs for the name/logo on a promotional/affiliate site (terms 8.3(e)(iii) and 13);
   then `fomo.brand_authorization_verified: true`. The logo file is `scripts/brand/fomo_symbol.png` (official favicon).
2. Real, verified records (zero is valid) and, for convergence, the live positions feed.
3. Replay, shadow mode and the owner's approval of the preview (METHODOLOGY_V3).
4. Referral: only the owner's own `fomo.family/r/<code>` with `referral.permission_verified: true`; disclosure is shown next
   to JOIN FOMO VIA NEXORA.
