# Marketplace catalog (hacs/default)

Home Assistant 2026.11 replaced HACS with the built-in **Marketplace**; its catalog is still the
`hacs/default` repository. Gunkly was submitted on 2026-11-29 as
https://github.com/hacs/default/pull/15252 (release v0.4.1; the HACS action and hassfest passed without
ignores). The review queue takes months; until then people install with **Add from link** (README).

## While the PR is open

- Do not request reviewers (the template says that gets a PR closed).
- If their bot fails, or the PR is set to draft: fix it here, make a new release, then mark the PR
  "Ready for review" again.
- Keep `validate.yml` green with no warnings: it runs the same `ghcr.io/hacs/action:main` image as the
  catalog (the pinned `hacs/action` tag is only a wrapper), which fails additions on any hassfest
  `[BRAND_IMAGES]` warning. Brand images: `brands.md`.

## After the merge

Remove the "Not listed yet? Add from link" fallback from the README, the website's Home Assistant page
and the in-app Settings, Integrations, Home Assistant card, if it says the same. The next scheduled scan
lists Gunkly in the Marketplace.
