# RA.EE harvest — VAU / SAAGA

Browser-fleet relay for [Rahvusarhiiv](https://www.ra.ee/) **SAAGA** digitized units (session cookie `VAUSESSION` on `www.ra.ee`). Fleet setup: [research/browser-fleet.md](../../research/browser-fleet.md). Mirrors the IRDC pattern in `projects/irdc_harvest/`.

## Prerequisites

[browser-fleet](../../research/browser-fleet.md) healthy (`mcpbundles local call browser-fleet fleet_doctor`).

```bash
mcpbundles local call browser-fleet fleet_acquire \
  '{"owner":"family-tree-ra-harvest","profile":"family-tree","new_window":true}'
# save lease_token → runner/.ra_lease
```

Log into **VAU** once in the `family-tree` Chrome window if SAAGA redirects to login.

## SAAGA single unit

```bash
python3 projects/ra_harvest/runner/saaga_harvest.py \
  --shc EAA.4918.1.1863 \
  --out sources/corpus/toerne-stump-genealogy-card-eaa-4918-1-1863/images
```

Opens `_purl.php?shc=…`, walks frames via thumbnail `browser.php` links, saves `frame-NNN-*.png`.

## VAU copy orders

Draft orders are created in the VAU UI (`Order` → Copy Order → research copy €0.80 → genealogical purpose). **Compose** and payment require manual confirmation in Chrome (phone number on account, per-line **Confirm**).

Gitignore: `runner/.ra_lease`, `runner/out/`.