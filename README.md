# Daniel Beránek Apps

A static directory of public applications and interfaces by Daniel Beránek.

## Homepage identity

The `host.homepageHeadline` field is this site's authored H1 source. Its exact match with the visible homepage H1 and `CollectionPage.headline` is a local source-to-output integrity check, not a universal rule that every H1 must equal a website or organisation name. See the shared [DIO/ODI Project Landing-Page Identity and H1 Guidance](https://github.com/dan-beranek/dio-odi-reference-model/blob/main/docs/project-landing-page-identity-and-h1-guidance.md) for scope, exceptions, and the distinction between structural validation and semantic review.

## Agent discovery

The reviewed source of truth is `discovery/catalog-source.json`. The generated manifests are published at:

The `host.homepageHeadline` field is the canonical homepage H1. The structured-data validator checks it against the visible H1 and Schema.org `CollectionPage.headline`; the discovery generator mirrors it into both LLM context files.

- ARD v0.91: `/.well-known/ard.json`
- Common AI Catalog v0.9: `/.well-known/ai-catalog.json`

Regenerate both files after changing the source:

```bash
python scripts/generate_agent_discovery.py --write
python scripts/generate_agent_discovery.py --check
```

The same deterministic generator is run in GitHub Actions to reject stale or invalid projections. The root `.nojekyll` marker ensures GitHub Pages publishes the hidden `.well-known` directory as static content.


## Direct DIO Intro application

- Czech-first entry point: https://apps.danielberanek.cz/dio-intro/
- English version: https://apps.danielberanek.cz/dio-intro/en/
- Source repository: https://github.com/dan-beranek-apps/dio-intro

DIO Intro is published directly under the existing Apps-domain CNAME. This repository is the single GitHub Pages host for `apps.danielberanek.cz`; the application does not use an intermediate landing page or a separate Pages origin. `metadata/dio-intro-deployment.json` pins the source commit, and CI verifies that the committed static route is byte-for-byte reproducible from that source.
