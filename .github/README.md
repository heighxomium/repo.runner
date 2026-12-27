# repo.runner

Public GitHub Actions runner for the repositories.

## Repositories

Here's the repository list and their description.

| Repository | Prefix | Project Name|
| --- | --- | --- |
| repo.001 | R1 | MLBB Plus |

## Supabase migrations

Follow the [Supabase database migration and rollback policy](DATABASE_MIGRATIONS.md) for every schema change. Each new migration must include a sibling `.rollback.md` plan. Applied migrations are immutable; production corrections ship as new compensating migrations.

## Required secrets

Configure read/publish tokens as repository secrets or grant the selected Actions environment access to them.

| Secret | Required | Scope | Workflow / job | Purpose |
| --- | --- | --- | --- | --- |
| GH_ORG | For all workflows | All organization repositories | All workflows / jobs | Used to access all repositories in the organization. |

| repo.001 Secret | Required | Scope | Workflow / Job | Purpose |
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
