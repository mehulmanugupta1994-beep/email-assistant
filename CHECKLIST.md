## Latest verified checkpoint — 29 December 2026 (PR #98 release)

- PR #98 merged to `main` as `a8f29f6de8fb85b4667b7489a260ad2f413e236d`: Gmail Inbox, Sent and Trash reconciliation now restart a bounded list request once without a saved page token when Gmail rejects that token with HTTP 400; non-400 failures still propagate. Sent and Trash retain independent durable cursors from PR #96.
- PR validation run #593 (run ID `52294037829`) passed all validation stages. Post-merge CI run #594 (run ID `52333349082`) is now confirmed `success`, including backend/PostgreSQL tests, frontend build/session tests, shell validation, backup/restore, Drive helper compilation and Docker image build.
- Render deployment `dep-dcp8j0a9lscs73dt06ag` for the exact PR #98 merge commit is confirmed `live` (finished 28 December 2026 at 16:09:12 UTC).
- GitHub currently reports no open pull requests and no open issues.
- Render direct service variable-name audit lists Neon/database and encryption configuration, plus Gemini configuration keys. It does not list `GITHUB_WORKER_TOKEN`, `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET`; linked environment groups are not included in this audit. Do not inspect or disclose secret values.
- No live Gmail mailbox acceptance was possible because Gmail OAuth is not configured in the direct service variable list. No email was sent. CI/deployment success is not proof of provider delivery or full account acceptance.

## Remaining owner-side acceptance blockers

1. Add the repository-scoped GitHub Actions worker-dispatch token directly in Render (Actions: Read and write) to enable immediate Sync Now dispatch. Never paste it into chat, issues or Git.
2. Configure Google OAuth Web client ID/secret and callback URI in Render (including linked environment groups) if Gmail connectivity is required.
3. Install/enrol the Apple Shortcut on a Mac/iPhone and verify native Notes/Reminders creation and completion receipts.
4. Run controlled provider acceptance using a non-critical mailbox: sync, full thread, read/unread, Trash, reply, forward and outbound send. Verify provider state and delivery separately; never blindly retry an uncertain send.
5. Keep private-email AI disabled until commercial integration approval, compliant runtime/token architecture and explicit user consent are in place. Do not add paid API fallbacks.
6. Complete an off-device encrypted backup/restore drill and independent security review.

---

## Latest verified checkpoint — 28 December 2026 (PR #96 Gmail pagination release)

- PR #96 merged to `main` as `58751227f24341ca874fc4974949e1dd05300087`.
- Change: Gmail Sent and Trash reconciliation now persist independent query/page-token cursors on each account and resume across bounded worker runs. Startup-safe column additions support existing deployments. Inbox pagination behavior was not changed.
- PR validation run #591 (run ID `52260406007`) passed all 15 validation stages: backend compilation and PostgreSQL tests, frontend build/session tests, shell validation, backup/restore tests, Drive helper compilation and Docker image build.
- Post-merge CI run #592 (run ID `52260974967`) also passed all validation stages.
- Render deployment `dep-dcp28029lscs73diu1qg` for the exact merge commit is confirmed `live`; Render event history records successful build and deployment at 08:56:07 UTC.
- Render application logs after deployment show repeated `GET /api/health` responses with HTTP 200 (latest inspected: 09:11:11 UTC).
- GitHub reports no open pull requests at this checkpoint. The recent issue listing contains merged PR #96 and earlier closed PRs; no separate open issue was surfaced.
- This confirms automated validation, deployment and health checks only. Gmail OAuth is not configured in the direct Render service environment audit, so no live Gmail pagination acceptance was possible. No email was sent.

## Current owner-side acceptance blockers

1. Add the repository-scoped GitHub Actions worker-dispatch token directly in Render (Actions: Read and write) to enable immediate Sync Now dispatch. Never paste it into chat, issues or Git.
2. Configure Google OAuth Web client ID/secret and callback URI in the appropriate Render environment (including linked environment groups) if Gmail connectivity is required.
3. Install/enrol the Apple Shortcut on a Mac/iPhone and verify native Notes/Reminders creation and completion receipts.
4. Run controlled provider acceptance using a non-critical mailbox: sync, full thread, read/unread, Trash, reply, forward and outbound send.
5. Keep private-email AI disabled until commercial integration approval, compliant runtime/token architecture and explicit user consent are in place. Do not add paid API fallbacks.
6. Complete an off-device encrypted backup/restore drill and independent security review.

---

## Latest verified checkpoint — 28 December 2026 (PRs #93–#94)

- [x] PR #93 iCloud Sent-folder reliability fix merged.
- [x] Post-merge CI run #589 passed all validation steps, including Docker image build.
- [x] PR #94 handoff/checklist update merged.
- [x] Render deployment for PR #94 main commit is live; repeated health checks returned HTTP 200.
- [ ] Add Render GitHub worker-dispatch token (Actions: Read and write) directly in Render.
- [ ] Configure Gmail OAuth only if Gmail is required; confirm linked Render environment groups as well.
- [ ] Install/enrol Apple Shortcut and test Notes/Reminders end to end.
- [ ] Run non-critical live mailbox acceptance for sync, full thread, read/unread, Trash, reply, forward and outbound send.
- [ ] Keep private-email AI disabled until commercial integration approval and compliant architecture; maintain explicit consent gates and no paid fallback.
- [ ] Complete encrypted off-device backup/restore drill and independent security review.

---

## Latest verified checkpoint — 28 December 2026 (PR #93)

- [x] PR #93 merged as `fae14e8c19b0aeee0ec66de90be6747c80fd0a4e`; iCloud Sent-folder discovery now handles common aliases and fails closed on LIST/missing/unopenable Sent folder.
- [x] PR CI run #588 (`52257573417`) passed backend/PostgreSQL, frontend, shell, backup/restore, Drive helper and Docker checks.
- [ ] Render deployment `dep-dcp1vcjbc2fs7391nl90` was building at 08:37 UTC; verify `live` and health before marking deployed.
- [ ] Add Render GitHub worker-dispatch token (Actions: Read and write) directly in Render.
- [ ] Configure Gmail OAuth only if Gmail is required.
- [ ] Install/enrol Apple Shortcut and test Notes/Reminders end to end.
- [ ] Run non-critical live mailbox acceptance for sync, thread, read/unread, Trash, reply, forward and outbound send.
- [ ] Keep AI blocked until commercial integration approval and compliant architecture; maintain explicit consent gates and no paid fallback.
- [ ] Complete encrypted off-device backup/restore drill and independent security review.

---

# Delivery checklist — Email Assistant

**Status verified on 28 December 2026, after PR #91 and a live scheduled iCloud worker run.** PR #89's CI runs #585 and #586 passed; PR #91 Pages run #131 passed build and deploy; Render deployment `dep-dcp10861egvs73c6ss3g` for main `7f99a55011977c73e36651546840ffb95ae083b2` is live. Scheduled worker run #268 (`52251961451`) connected to Neon and completed iCloud account #1 sync job #160 on attempt 1. This verifies scheduled iCloud sync execution, not all mailbox actions or delivery.

## Latest completed reliability work

- Gmail OAuth state replay/concurrency protection (PR #89): atomically consumes state before code exchange; rejects expired, unknown and replayed state; regression tests cover single-use and expiry.
- Worker database-transaction recovery (PR #88): roll back a failed SQLAlchemy session, reload job/account state, and safely record bounded retry or terminal failure.
- iCloud Trash/Sent FETCH fail-closed handling (PR #87).
- iCloud Inbox UID FETCH failure retry handling (PR #86).
- Stale sync-job recovery regression coverage (PR #85).
- Race-safe scheduled sync occurrence claims (PR #84).
- Malformed nested email HTML sanitisation hardening (PR #83) and adversarial sanitizer coverage (PR #82).
- Per-user default-off private-email AI consent gates (PR #81).

## Still pending

- **Owner configuration:** GitHub worker-dispatch token in Render; Gmail OAuth credentials if Gmail is required; Apple Shortcut installation/enrolment.
- **Live provider acceptance:** connect a non-critical mailbox and test sync, read/unread, Trash, thread retrieval, reply, forward and outbound send.
- **AI integration:** keep blocked pending commercial approval and a compliant architecture. Do not add paid API/credit fallbacks.
- **Operational acceptance:** perform an off-device encrypted backup and non-production restore drill; complete independent security review.

---|---|
| React dashboard and FastAPI API | Built | Render currently serves the dashboard/API at https://email-assistant-mehul.onrender.com. Cloud Run image is prepared but not deployed. |
| PostgreSQL-compatible database layer | Built | Accepts Neon pooled PostgreSQL URL and adds TLS when absent. |
| User login and encrypted mailbox credentials | Built | PBKDF2 password hashing, HttpOnly/Secure/SameSite session cookie in production, encrypted provider credentials and single-user bootstrap. |
| Login and browser-origin protections | Built | Persistent lockout after five failed sign-ins for 15 minutes; production state-changing browser requests require the exact configured Origin. Apple device-token routes use their separate token authentication. |
| iCloud IMAP inbox import | Built | Initial 90 days; resumable 500-message batches. |
| Gmail OAuth + Gmail API | Built | Google OAuth Web client and redirect URI still need setup. |
| Incremental sync and deduplication | Built | Persisted provider cursors/page tokens. |
| iCloud UID handling for no-Message-ID mail | Built | Stored UID is bound to mailbox UIDVALIDITY; stale IDs are blocked. |
| Provider-confirmed read/unread and Trash | Built | Read and unread write-back plus Trash require provider confirmation before local state is changed. Real-account validation pending. |
| Reply All drafts and send approval | Built | To/CC/BCC; From locked; editable internal draft; explicit approval; check Sent after uncertain response. |
| New outbound composer and send approval | Built | Sender selection is mandatory with no default From; drafts are stored internally and require final approval; uncertain provider results block blind retries. |
| Forward drafts and approval | Built | Separate internal draft; source-account From; optional original attachments; sent outside original thread; explicit approval and uncertain-send protection. |
| Follow-ups workspace | Built | All/Action Required/Awaiting Response filters, overdue state, open source email, manual creation from the dashboard or selected email, edit, snooze, complete and remove tracking item without changing the email. |
| Follow-up lifecycle tests | Built | API integration test covers edit, snooze visibility, unsnooze, complete, remove and retention of source email. |
| Linked email conversations | Built | Authenticated link/unlink controls; backfills existing thread, appends future syncs once, retains history and deduplication ledger after unlink; Gmail native thread IDs and iCloud References/In-Reply-To root keys. |
| Email conversation sync tests | Built | API test covers backfill, no duplicates, worker append-once, unlink stop, relink without duplicates and destination conflict; iCloud root-key resolution test. |
| Full provider-thread retrieval | Built | On-demand iCloud/Gmail retrieval includes available messages from Sent and Inbox, chronologically; returns scan diagnostics and discloses when completeness cannot be confirmed. Live provider acceptance pending. |
| Conversation-length handoff | Built | `docs/continuation-handoff.md` records architecture, verified state, pending owner actions and next engineering steps. |
| User-editable sync times and missed-slot catch-up | Built | Uses timezone-aware due-slot state and unique schedule-run keys. |
| Bounded worker retries and stale-job recovery | Built | Retries at 5/10-minute intervals; requeues interrupted jobs. |
| Singleton background worker lease | Built | Neon-backed 20-minute lease prevents overlapping Cloud Run Job runs and expires after interrupted execution. |
| Sync job visibility in dashboard | Built | Recent job activity shown under Accounts & Settings. |
| Render dashboard/API deployment | Live | Render service `email-assistant-mehul` is live on the free plan. Latest confirmed deployment is PR #87 merge commit `1f5ea7f80f8012e40597e0ce92ee226dce34f05b`, deployment `dep-dcovtrs9v7es73e20v50`. |\n| Cloud Run dashboard/API deployment | Prepared | Deployment script includes dashboard and database-backed health checks. Google Cloud project, billing, deployment and worker IAM are not verified; do not describe Cloud Run as live. |
| Cloud Run one-shot worker job | Prepared | Uses same container image and Neon/field-key secrets. Runtime service identity and scheduler identity each receive job-scoped run invoker permission. |
| Immediate manual worker trigger | Code prepared; live trigger pending | Sync Now and first account sync commit durable jobs and attempt the configured Cloud Run worker trigger. Cloud Run is not deployed/verified; scheduled GitHub Actions runs currently provide the verified background worker execution. |
| Scheduled mailbox worker | Live and verified | GitHub Actions cron checks the seven configured slots every two hours from 08:00 through 20:00 IST. A 23 Dec run completed an iCloud sync job successfully. |\n| Cloud Scheduler background trigger | Prepared, not deployed | The Cloud Run alternative includes a 15-minute worker wake-up, but is not the current production scheduler. |
| Neon database | Created | Free-tier Email Assistant project and production branch are ready. Direct inspection on 16 Nov 2026 found no application tables; first successful app startup should initialise them. |
| Per-email card actions | Built in main | Each email card has its own View Original, Prepare Reply, Read/Unread, Delete, Block Sender, Summarise Entire Thread and Ask a Question controls. AI actions report the approval blocker without returning fabricated output. |
| Provider-confirmed read and unread | Built in main | Both directions update iCloud/Gmail first; local state changes only after provider confirmation. |
| No notifications | Built | No proactive notification delivery in current implementation. |
| Per-user AI email-processing consent | Built in main | PR #81 adds separate persisted, default-off Gemini and external-provider permissions; missing settings fail closed and processing checks consent before private email transmission. |
| AI summaries/replies/task execution | Blocked pending approval | ChatGPT Go can be eligible in participating commercial apps, but this app has no commercial SIWC approval. Official open-source DevKit is noncommercial and is not used for business email processing. No API/credits fallback. |
| Attachments | Partially built | Original attachments can be listed, viewed and downloaded from the provider. AI extraction/analysis and Office-format previews are not implemented. |
| Apple Notes/Reminders | Queue and device APIs built; Shortcut runbook added; live acceptance pending | Device enrolment, command queue, polling, leases, idempotency and result receipts are implemented. `docs/apple-shortcuts-setup.md` now gives the enrollment and queue-runner recipe. A private Shortcut must still be created/run on an enrolled Mac/iPhone and verified with a real Note and Reminder. |
| OpenAI commercial SIWC approval | Pending | Owner must request approval; do not embed the noncommercial DevKit for business use. |
| Live provider acceptance test | Pending | Must test with non-critical mailbox. |
| Email HTML sanitizer hardening | Built in main | PR #82 added adversarial regression coverage. PR #83 replaces depth counters with tag-aware blocked-content stacks, fails closed on mismatched nested tags and treats void blocked tags safely. CI run #572 passed all validation steps. PR #87 additionally makes iCloud Trash/Sent FETCH failures retryable and validates malformed response handling; CI run #52233627346 passed all validation steps. |\n| Initial authentication security controls | Built | Persistent five-failure/15-minute login lockout and production Origin validation are covered by automated tests. |
| Encrypted database backup tooling | Built; live backup/restore drill pending | `scripts/backup-neon.sh` creates an encrypted custom-format dump and checksum; `scripts/restore-neon.sh` restores to a fresh target only after explicit confirmation. `docs/backup-restore-security.md` documents the zero-new-service-cost runbook. A real off-device backup and non-production restore drill are still owner-side acceptance tasks. |
| Production audit and backups/restore | Partially complete | Security runbook and encrypted backup/restore scripts are in Git; Render/Neon settings and app security controls are documented. Independent security review, off-device copy, restore drill and live provider acceptance remain outstanding.

## Deployment acceptance

1. Create a Google Cloud project and link a billing account; review pricing and create a budget alert.
2. Run `bash scripts/deploy-cloud-run.sh` from the repository root in Google Cloud Shell or a machine with gcloud CLI. The script prompts for Neon connection and dashboard login; secrets are entered privately and stored in Google Secret Manager.
3. Confirm the deployment script's initial Cloud Run Job execution succeeds against Neon.
4. Add the printed Google OAuth callback URI to the Google OAuth Web client; set up OAuth credentials if Gmail is being connected.
5. Sign into the Cloud Run dashboard and connect a non-critical test iCloud mailbox and/or Gmail account.
6. Confirm Cloud Scheduler job `email-assistant-mail-sync` is enabled, and Cloud Run worker job executions complete; use manual Execute for a test rather than waiting for a scheduled interval.
7. Check that emails appear, read/Trash actions update the provider, and a test reply reaches a mailbox you control.
8. Review Google Cloud billing and Neon usage after initial operation. Free allowances are limits, not an assurance of zero cost.

Render deployment is verified, but Google Cloud Run deployment and live provider acceptance remain pending. The scheduled worker workflow completed successfully on 24 December 2026; its run status does not by itself prove a fresh mailbox import occurred in that particular run. full acceptance of read/unread, Trash, restore, thread retrieval and sending still requires a controlled user-led test.


## Additional completion notes (24 December 2026)

- Added the private Apple Shortcuts enrollment/queue-runner guide at `docs/apple-shortcuts-setup.md`; the UI's existing setup-guide link now resolves to a real file.
- Added encrypted logical backup and guarded restore scripts. The scripts use a temporary permission-restricted `.pgpass` file so the database password is not passed as a process argument; the backup passphrase is prompted interactively.
- CI now runs `bash -n` against both backup/restore scripts. A passing shell syntax check does not prove a live backup/restore works.
- Neon production database was inspected read-only: database `neondb`, PostgreSQL 18.7, current size approximately 9.0 MiB. This is a point-in-time size check, not a backup.
- Render service is configured on the Free plan. No Google Cloud resources or paid services were created.

- Updated `README.md` to remove stale five-minute/three-slot worker instructions and align the documented schedule with the seven two-hour IST slots.
- Documented the two independent, default-off private-email AI consent controls and clarified that global provider switches remain additional gates.
- Corrected the README's production worker/Render description and clarified that passing tests do not establish live mailbox acceptance.

- Fixed the dashboard's Apple Shortcuts setup-guide link to point to `mehulmanugupta1994-beep/email-assistant`; the old URL referenced an obsolete GitHub account. GitHub CI run #562 passed all validation steps for this frontend change.
\n\n- PR #83 merged as `9727860a2aea1dd08814d2675ffcfa5f884e1eee`; CI run #572 for its head commit passed backend/PostgreSQL, frontend, shell, backup/restore, helper compilation and Docker image validation.\n- Render deployment for PR #83 merge commit is currently building; live deployment and post-deploy health check remain to be confirmed.\n

## Additional completion notes (28 December 2026)

- PR #87 merged as `1f5ea7f80f8012e40597e0ce92ee226dce34f05b`. iCloud Trash reconciliation and Sent-folder import now raise retryable errors for non-OK FETCH responses and fail closed on malformed non-empty responses. A message expunged after SEARCH but before FETCH remains a tolerated empty-success case.
- PR #87 CI run #52233627346 passed the complete validation workflow, including backend/PostgreSQL, frontend, shell, backup/restore, Drive helper compilation and Docker build.
- Render deployment `dep-dcovtrs9v7es73e20v50` for the merge commit is confirmed `live`. This confirms deployment, not live mailbox connectivity or message delivery.
- No mailbox credentials were used and no email was sent during this work. Owner-side configuration and controlled provider acceptance remain pending.


## Additional live verification — 28 December 2026

- GitHub Actions scheduled mailbox run #268 (run ID `52251961451`) completed successfully on current main. The workflow's secret preflight passed, dependencies installed, and the scheduled worker ran against Neon.
- Worker logs: queued one due scheduled sync; iCloud account #1 job #160 completed on attempt 1; worker processed one job and exited normally. No email was sent. Background Gemini summaries, Groq and Cloudflare AI remained disabled.
- Render Environment audit checked variable names only (never values). Required database and field-encryption variables are present. `GITHUB_WORKER_TOKEN`, `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are not listed on the service. Scheduled GitHub Actions worker execution is working; the missing Render token affects immediate worker dispatch from Sync Now, not the scheduled fallback. Gmail OAuth remains unavailable until its credentials are configured.
- PR #91 Pages workflow run #131 completed successfully across build, artifact upload and deploy jobs. Render main deployment `dep-dcp10861egvs73c6ss3g` is live.
- Still pending: Render GitHub dispatch token for immediate Sync Now; Gmail OAuth if desired; controlled tests of provider read/unread, Trash, restore, thread retrieval, replies, forwards and outbound sends; Apple Shortcut installation/enrolment; approved commercial AI architecture; encrypted off-device backup/restore drill and independent security review.
