# Supabase database migration policy

This policy applies to the `repo.001` Supabase project and its migration workflow.

## 1. Treat applied migrations as immutable

- Give every migration a unique, timestamped filename and commit it with the application change that requires it.
- Once a migration has been applied to a shared Supabase environment, do not edit, rename, reorder, or delete it.
- Do not change the meaning of an already-applied migration to make the files look cleaner. Supabase records applied migration versions; changing old SQL can make repository history disagree with the database.
- If a change is needed after a migration has been applied, add a new forward migration that safely brings the schema/data to the intended state.

A migration that has only been created locally and has not been applied or shared may be amended before it is committed for deployment. If there is any doubt about whether it has been applied, check the migration history in Supabase before changing it.

## 2. Every migration needs a rollback plan

For each new file in `supabase/migrations/`, add a sibling Markdown file named:

```text
<same-migration-filename>.rollback.md
```

Example: `20270101090000_add_profile_status.sql` must have `20270101090000_add_profile_status.sql.rollback.md`.

The rollback note must state:

1. **Purpose** — what the migration changes.
2. **Reversal / compensation** — exact SQL or the follow-up migration needed to reverse it. If it cannot safely be reversed, say so and describe the forward-only recovery.
3. **Data impact** — whether rollback loses, transforms, or cannot restore data. Explicitly call out destructive operations such as dropping columns/tables or deleting rows.
4. **Operational steps** — prerequisites, backup/restore needs, deployment order, and whether application code must be rolled back or kept compatible.
5. **Verification** — queries or checks that prove the rollback or compensation worked.

A rollback note is a plan, not permission to run destructive SQL automatically. Review the note before any production rollback. Prefer a tested compensating migration over manually editing migration history.

## 3. Production rollback procedure

Supabase migrations run in sequence; they are not automatically reversed by deploying an older application version.

When a production migration causes a problem:

1. Stop or limit the affected application operation if needed.
2. Inspect the deployed migration and current production schema/data.
3. Read its rollback note and assess data loss and compatibility.
4. Prefer a new, reviewed compensating migration that moves the database forward to a safe state.
5. Back up affected data before any destructive operation.
6. Apply the recovery in a controlled deployment and verify the resulting schema and data.
7. Record the incident and recovery in the pull request or release notes.

Do not delete rows, drop columns, or reset a production database merely to make migration history match an older code version. Supabase migration-history repair changes tracking metadata; it does not execute SQL to undo a migration.

## 4. Pre-release cleanup

Before a migration has been applied to a shared environment, independent create-then-drop work may be consolidated or removed if doing so is safe and the final migration history remains coherent.

Do not remove a historical migration pair simply because a later migration reverses its schema change. In particular, preserve these already-recorded migrations as history:

- `20261225000000_app_releases`
- `20261225010000_remove_app_releases`

The production project's migration history records both as applied. Do not edit, rename, or delete either file; future changes must be new migrations.

## 5. Pull request checklist

Before merging a migration change, confirm:

- [ ] The migration has a unique timestamp and descriptive name.
- [ ] A matching `.rollback.md` file exists and covers all five items above.
- [ ] The SQL has been reviewed and tested against a disposable/local or preview database.
- [ ] The migration order and compatibility with the currently deployed application have been checked.
- [ ] Destructive or irreversible data changes are explicitly identified.
- [ ] No previously applied migration has been modified.
