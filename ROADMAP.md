# Tourism Experience Analytics engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-tourism.vercel.app/) · [Health](https://ishank-tourism.vercel.app/api/health)

The FastAPI release ranks attractions using shared visitor counts aggregated by `build_demo.py` and indexed by `hosted/index_catalog.py`. The current catalog contains 30 attractions. The local Streamlit application also loads classifiers and rating models.

The following work is planned. Complete each phase’s acceptance checks before promoting the next release.

## Phase 1 · Immediate hardening and technical debt

- [x] Guard against distinct places sharing a display name in `build_demo.py`. Keep stable place identifiers internally and add tests for missing ratings, duplicate visits and inconsistent categories.
- [x] Test the ten-visitor and ten-shared-visitor cutoffs at nine, ten and eleven. Ensure `hosted/index_catalog.py` rejects orphan destinations and self-links before publishing `visits.db`.
- [x] Exercise each `mode` in `hosted/main.py`. Show an explicit empty state in `hosted/app.js` when a valid attraction has no qualifying neighbors. Distinguish unknown places from backend failures.

**Acceptance** For every current attraction and all three modes, return at most five distinct neighbors with deterministic ties. An unknown title produces 404 and an out-of-range mode produces 422.

**Phase 1 verification** — Validated attraction links, recommendation thresholds and empty results. 2 tests, catalog build and live API checks.

## Phase 2 · Production infrastructure and CI/CD

- [x] Create a multi-stage Dockerfile that runs `python hosted/index_catalog.py` on approved `demo/data.js`. Copy the API, browser assets, runtime dependencies and read-only database to a non-root image. Use `docker-compose.yml` for API and browser smoke tests.
- [x] Add GitHub Actions for Ruff, fixture tests, SQLite integrity and a release file allowlist. Keep visitor CSVs, model pickles and notebooks out of the public build context.
- [x] Deploy the prepared `hosted/` directory to Vercel preview. Check the catalog count and exercise a selected attraction before promotion. Roll back the API and database together.

**Acceptance** A clean build using aggregate inputs reproduces the approved place and edge counts. The preview returns the same ordered lists as the container and no raw visitor records.

**Phase 2 verification**

Actions exercised the read-only image and browser. A packaged release and its protected preview returned matching ordered results for one attraction across all three modes. Production served 30 places and passed all three queries. Verify exact container-to-preview parity and rehearse a paired rollback.

The release used the Vercel CLI. The optional Actions deployment job still needs repository settings and a production token.

## Phase 3 · Observability and benchmarking

- [ ] Record release, ranking mode, candidate count, latency and status as structured JSON. Alert on missing catalogs and large increases in empty lists.
- [ ] Compare overlap, hybrid and rating orders on a fixed fixture. For authorized source data, hold out entire visitors before rebuilding similarities and report hit rate at five, catalog coverage and results by place popularity.

**Acceptance** CI publishes latency percentiles and coverage for each mode. A model or weight change requires a reproducible comparison with the previous ranking and no new privacy-threshold violations.

## Phase 4 · Advanced feature expansion

- [ ] Show whether category agreement, shared demand or ratings contributed to each result. Use thresholded overlap bands and suppress small cohorts.
- [ ] Add itinerary filters and optional relevance votes only after a retention policy and a separate write store exist. Evaluate the resulting ranking offline against the frozen holdout before a gradual rollout.

**Acceptance** Removing a filter restores the baseline list. With feedback disabled, no vote is stored and existing recommendation requests still work.
