# bifrost-clean

A patched image of [Bifrost](https://github.com/maximhq/bifrost) with the sales surfaces removed.

No Bifrost source lives in this repo. It contains a patcher (`patches/clean-sales-stubs.py`) and a GitHub Actions build that clones an upstream tag, applies the patch, and pushes an image to GHCR.

## What the patch does

Four edits to the WebUI source:

1. Removes the book-a-demo button in `contactUsView.tsx`.
2. Removes the production-setup promo card in `sidebar.tsx`.
3. Hides enterprise-only top-level sidebar items (`enterpriseOnly` flag).
4. Hides enterprise-only sidebar subitems.

All routes and pages are kept and no files are deleted. Open-source governance features (Virtual Keys, Teams, Customers) stay visible.

A source patch is used because the WebUI is embedded in the Go binary (`//go:embed all:ui`) and cannot be edited at runtime.

Each anchor must match exactly one line; a mismatch fails the patcher and stops the build.

## Run the patcher locally

```
BIFROST_UI_DIR=/path/to/bifrost/ui python3 patches/clean-sales-stubs.py
```

## Build

The build tracks upstream automatically. A daily cron picks the newest stable `transports/vX.Y.Z` tag and builds it only if that version is not already in GHCR, so `:latest` never moves backwards.

Manual trigger (blank `tag` = newest upstream release):

```
gh workflow run build.yml
gh workflow run build.yml -f tag=transports/v2.8.0
gh workflow run build.yml -f tag=transports/v2.8.0 -f force=true
```

Pushes to `main` also build when a file under `patches/` or the workflow itself changes.

Output is a `linux/arm64` image published to GHCR:

- `ghcr.io/cjemorton/bifrost-clean:transports-v2.8.0`
- `ghcr.io/cjemorton/bifrost-clean:latest`

## Use

Pin the version tag in production:

```
image: ghcr.io/cjemorton/bifrost-clean:transports-v2.8.0
```

Pinning means a new upstream release is built automatically but deployed only when you change this line. Use `:latest` instead if you want releases to deploy on their own.

## Fixing a broken patch

When a new upstream release changes the code, the build fails with `ANCHOR MISMATCH` and names the failed edit; the previous image stays in place. Update that anchor in `patches/clean-sales-stubs.py` and push.

## Anchors

| Edit | File | Anchor |
|---|---|---|
| 1 | `contactUsView.tsx` | `bfd_ent` |
| 2 | `sidebar.tsx` | `if (!IS_ENTERPRISE && mounted && !isProductionSetupDismissed)` |
| 3 | `sidebar.tsx` | `const hadSubItems = !!item.subItems?.length;` |
| 4 | `sidebar.tsx` | `sub.hasAccess !== false` |
