# repo.runner

Public GitHub Actions runner for the repositories.

## Required secrets

Configure read/publish tokens as repository secrets or grant the selected Actions environment access to them.

| Secret | Required | Scope | Workflow / job | Purpose |
| --- | --- | --- | --- | --- |
| GH_ORG | For all workflows | All organization repositories | All workflows / jobs | Used to access all repositories in the organization; needs write access to repo.001 for release/tag deletion (`R1_maintenance.yml`) and release publishing + dataset commits (`R1_release.yml`) |

| repo.001 Secret | Required | Scope | Workflow / job | Purpose |
| --- | --- | --- | --- | --- |
| `R1_P12` | For publish | Repository | `R1_release.yml` → `build` | Base64-encoded `.p12` upload keystore; if unset, publishing skips and builds debug |
| `R1_PASS` | With `.p12` | Repository | `R1_release.yml` → `build` | Single password for the `.p12` (PKCS#12 uses one password for both store and key) |
| `R1_ALIAS` | With `.p12` | Repository | `R1_release.yml` → `build` | Signing key alias inside the `.p12` |
| `R1_EXPECTED_CERT_SHA256` | Optional | Repository | `R1_release.yml` → `build` | Explicit installed-signer SHA-256 pin; if unset, the pin is derived from the upload keystore |
| `R1_SB_URL` | For backend / publish | Repository | `R1_release.yml` → `build`; `R1_supabase.yml` → `function-drift`, `publish`, `cleanup-test`, `retention` | Supabase project origin URL |
| `R1_SB_SKEY` | For backend / publish | Repository | `R1_release.yml` → `build`; `R1_supabase.yml` → `function-drift`, `publisher-probe`, `publish`, `cleanup-test`, `retention` | Elevated server-side key, never bundle in app |
| `R1_SB_PKEY` | For live probes / publish | Repository | `R1_supabase.yml` → `publisher-probe`, `publish` | Client-facing publishable key |
| `R1_TEST_PASSWORD` | For live probes / publish | Repository | `R1_supabase.yml` → `access-test`, `publish` | Shared password for approved and unapproved test accounts |
| `R1_TEST_UNAPPROVED_EMAIL` | For `publish` | Repository | `R1_supabase.yml` → `publish` | Unapproved account email for strict delivery sweep |

## Repository event relays

`R1_release.yml` accepts `repository_dispatch` events with these types:

- `pr-relay`: checks an open PR without publishing. Draft PRs run Python checks but skip Kotlin; closed or stale events are skipped.
- `main-push`: validates the current `main` commit and runs asset checks and change detection before building. Relay-driven builds do not publish; use an approved manual `workflow_dispatch` release for publishing.
