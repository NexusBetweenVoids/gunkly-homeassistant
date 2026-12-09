# Marketplace catalog (hacs/default)

Home Assistant 2026.11 replaced HACS with the built-in **Marketplace**; its catalog is still the
`hacs/default` repository. Gunkly was submitted on 2026-11-29 as
https://github.com/hacs/default/pull/15252 (release v0.4.1; the HACS action and hassfest passed without
ignores) and merged on 2026-12-08: Gunkly is in the default catalog, so the Marketplace and HACS list it
without adding the repository by hand.

## Keeping the listing

- Keep `validate.yml` green with no warnings: it runs the same `ghcr.io/hacs/action:main` image as the
  catalog (the pinned `hacs/action` tag is only a wrapper), which fails on any hassfest
  `[BRAND_IMAGES]` warning. Brand images: `brands.md`.
- Every release needs a GitHub release (the catalog offers releases, not commits).
