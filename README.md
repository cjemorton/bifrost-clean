# bifrost-clean

A derived image of [Bifrost](https://github.com/maximhq/bifrost) with the sales surfaces removed.

This repo holds no Bifrost source. It holds a patcher and a build pipeline.
The pipeline clones an upstream tag, applies the patch, and builds the image.

## What the patch removes

1. The book-a-demo button in `contactUsView.tsx`.
2. The production-setup promo card in `sidebar.tsx`.
3. Enterprise-only top-level sidebar items.
4. Enterprise-only sidebar subitems.

The patch keeps every route and every page. It does not delete files.

## Why a patch and not a fork

The WebUI ships inside the Go binary. `transports/bifrost-http/main.go` embeds it with `//go:embed all:ui`.
There is no `ui/` folder at runtime. A sidecar cannot edit files inside the binary.
A source patch plus a rebuild is the only clean method.

## Governance items that stay

Virtual Keys, Teams, and Customers are open-source features. They have no `enterpriseOnly` flag. They stay visible.
The vendor flag `enterpriseOnly` is the classifier. There is no hand-written list.

Hidden items are Org Chart, Users, Business Units, User Provisioning, Roles and Permissions
and Access Profiles, Projects, and Audit Logs. That is 8 of 11 governance items.

## Run the patch locally

    BIFROST_UI_DIR=/path/to/src/ui python3 patches/clean-sales-stubs.py

The patcher makes 4 edits. Each anchor must resolve exactly once.
Any other count exits non-zero. A bad patch fails the build. That is the fail-safe.

## Build

A push to `main` rebuilds only when a file under `patches/` changes.
A README or docs commit does not start a build.

Start the workflow by hand and give the upstream tag:

    gh workflow run build.yml -f tag=transports/v2.8.0

The workflow builds `linux/arm64` on `ubuntu-24.04-arm` and pushes to GHCR:

- `ghcr.io/cjemorton/bifrost-clean:transports-v2.8.0`
- `ghcr.io/cjemorton/bifrost-clean:latest`

## Built and verified

The first build of `transports/v2.8.0` passed. All four edits applied. The typecheck passed.

| Item | Value |
|---|---|
| Digest | `sha256:94b607b53b333c1300bcdfe38f3843216323ed7bcbb0f88fa2ba0b1dc9babfb9` |
| Platform | `linux/arm64` |
| Build time | about 4 minutes |

Pin the image by digest. A digest cannot change under you.

## Use the image

Replace the image reference in the Coolify stack `bifrost_weaviate`:

    image: ghcr.io/cjemorton/bifrost-clean:transports-v2.8.0

## When an upstream release breaks a patch

The build stops with `ANCHOR MISMATCH` and names the failed edit.
Open the upstream file at the new tag and find the new text for that anchor.
Update the one anchor in `patches/clean-sales-stubs.py`. Push. The build runs again.

## Anchors

| Edit | File | Anchor |
|---|---|---|
| 1 | `contactUsView.tsx` | `bfd_ent` |
| 2 | `sidebar.tsx` | `if (!IS_ENTERPRISE && mounted && !isProductionSetupDismissed)` |
| 3 | `sidebar.tsx` | `const hadSubItems = !!item.subItems?.length;` |
| 4 | `sidebar.tsx` | `sub.hasAccess !== false` |
