# repo.runner

Public GitHub Actions runner for manually building a reviewed commit from private `heighxomium/repo.001`. The release workflow builds and verifies a production-signed APK on an ephemeral GitHub-hosted runner, then uploads it directly to a release in private `repo.001`. It does not publish the APK as a `repo.runner` artifact or release.

## Workflows

- `test.yml` checks out a selected private source SHA and runs Android unit tests, lint, and a debug build.
- `repo001-release.yml` runs only when manually dispatched from `main`. It requires the source commit to be reachable from `repo.001/main`, runs Python and Android checks, builds the signed release APK, verifies its embedded version, signature and hardening, then publishes the APK and SHA-256 checksum to private `repo.001`.

Release version names include the unique GitHub run ID. The Android `versionCode` is allocated as one greater than the highest code read from existing APK assets in private `repo.001` releases. Release jobs are serialized. If a historical APK cannot be inspected, the release stops rather than guessing a code.

## Required secrets

Configure read/publish tokens as repository secrets or grant the selected Actions environment access to them. Signing secrets should be placed in the `repo001-production-release` environment, which should require reviewer approval.

| Secret | Permission/use |
|---|---|
| `GH_ORG` | Contents read/write access to private `repo.001`; used for source checkout, release inspection and final publishing |
| `R1_RELEASE_KEYSTORE_BASE64` | Production upload keystore, base64 encoded |
| `R1_STORE_PASSWORD` | Keystore password |
| `R1_KEY_PASSWORD` | Signing key password |
| `R1_KEY_ALIAS` | Signing key alias |
| `R1_EXPECTED_CERT_SHA256` | Optional installed app-signing certificate fingerprint when it differs from the upload-key certificate |
| `R1_SUPABASE_PUBLISHABLE_KEY` | Optional client publishable key override; never use a Supabase service-role/secret key in this build |

The source Gradle build runs with signing variables in its environment, so only dispatch a reviewed source commit and protect changes to this public workflow. No secrets are provided to pull-request workflows.
