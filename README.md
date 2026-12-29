# repo.runner

CI/CD runner workflows for the `heighxomium` organization. This repository hosts GitHub Actions workflows that operate on other repos in the org (primarily `repo.001`).

## Workflows

| Workflow | File | Purpose |
|----------|------|---------|
| R1 Supabase | `.github/workflows/R1_supabase.yml` | Edge function tests, drift checks, dataset publishing, retention |
| R1 Release | `.github/workflows/R1_release.yml` | Android build, release publishing to repo.cdn |
| R1 Maintenance | `.github/workflows/R1_maintenance.yml` | Maintenance tasks |
| R1 Relay Events | `.github/workflows/R1_relay.yml` | CircleCI event relay |

## R1 Supabase

Dispatch-only workflow (plus a scheduled retention job). Select a task:

- `edge-tests` — Run Deno tests on Edge Functions, rebuild esbuild bundle, verify byte-stability
- `function-drift` — Compare deployed function body with the checkout's build (requires OAuth token)
- `access-test` — Live account access gate
- `publisher-probe` — Storage upload/download probes
- `publish-inspect` / `publish` / `publish-rollback` — Dataset generation lifecycle
- `cleanup-test` / `cleanup-retention` — Storage cleanup

## Secrets

| Secret | Purpose |
|--------|---------|
| `GH_ORG` | GitHub token for checking out repo.001 |
| `R1_SB_URL` | Supabase project origin (`https://<ref>.supabase.co`) |
| `R1_SB_SKEY` | Supabase Data API secret key (`sb_secret_...`) |
| `R1_SB_PKEY` | Supabase publishable key (`sb_publishable_...`) |
| `R1_SB_OAUTH_KEY` | Supabase OAuth personal access token (`sbp_...`) — required for `function-drift` Management API calls |
| `R1_TEST_PASSWORD` | Test account password |
| `R1_TEST_UNAPPROVED_EMAIL` | Unapproved test account email |

## Dispatching

Workflows are dispatched via the GitHub Actions UI or CLI:

```bash
gh workflow run "R1 Supabase" -f task=edge-tests
gh workflow run "R1 Supabase" -f task=function-drift
```

Note: dispatch reads the workflow file from the default branch (`main`). Merge changes to `dev` first.
