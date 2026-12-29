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

## Latest verified checkpoint — 28 December 2026 (PRs #93–#94 release verification)

- PR #93 application fix merged as `fae14e8c19b0aeee0ec66de90be6747c80fd0a4e`: iCloud Sent reconciliation discovers folder aliases and fails closed on LIST, missing-folder or selection failures.
- Post-merge GitHub Actions CI run #589 (run ID `52258199479`) completed successfully. All steps passed, including backend/PostgreSQL tests, frontend dependency installation/build/session tests, shell validation, backup/restore, Google Drive helper compilation and Docker image build.
- PR #94 documentation/checklist update merged as `c415df540570ced00f059f385ee6591ee2891947`.
- Render deployment `dep-dcp1vqh5efls73fgsm2g` for the exact PR #94 main commit is confirmed `live`. Render logs show application startup and repeated `GET /api/health` responses with HTTP 200 after deployment.
- GitHub reports no open pull requests and no open issues at this checkpoint.
- This is build/deployment verification, not a full live provider acceptance test. No email was sent during this verification.

## Remaining owner-side acceptance blockers

1. Add the repository-scoped GitHub Actions worker-dispatch token directly in Render (Actions: Read and write). Do not paste it into chat, issues or Git.
2. Configure Gmail OAuth client ID/secret and callback URI if Gmail connectivity is required. Render's service variable-name audit did not show `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET`; linked environment groups were not included in that audit.
3. Install/enrol the Apple Shortcut on a Mac/iPhone and verify native Notes/Reminders creation and completion receipts.
4. Run controlled provider acceptance using a non-critical mailbox: sync, full thread, read/unread, Trash, reply, forward and outbound send.
5. Keep private-email AI disabled until commercial integration approval, compliant runtime/token architecture and explicit user consent are in place. Do not add paid API fallbacks.
6. Complete an off-device encrypted backup/restore drill and independent security review.

---

## Latest verified checkpoint — 28 December 2026 (PR #93)

- PR #93 (https://github.com/mehulmanugupta1994-beep/email-assistant/pull/93) merged to `main` as `fae14e8c19b0aeee0ec66de90be6747c80fd0a4e`.
- Fix: iCloud Sent reconciliation discovers Sent folders from IMAP LIST (including aliases/namespaced names) and fails closed with a retryable error if LIST fails, no Sent folder exists, or no candidate can be selected. This prevents a skipped Sent-folder scan from being reported as a successful reconciliation.
- PR CI run #588 (run ID `52257573417`) completed successfully. Backend/PostgreSQL tests, frontend build/session tests, shell validation, backup/restore, Drive helper compilation and Docker image build all passed.
- Render deployment `dep-dcp1vcjbc2fs7391nl90` for this exact merge commit was observed `build_in_progress` at 08:37 UTC. Do not call this commit live until Render reports `live` and health checks pass.
- No live mailbox acceptance or outbound email send was performed as part of PR #93.

## Remaining owner-side acceptance blockers

1. Add the repository-scoped GitHub Actions worker-dispatch token directly in Render (Actions: Read and write); do not share it in chat or Git.
2. Configure Gmail OAuth client ID/secret and callback URI if Gmail connectivity is required.
3. Install/enrol the Apple Shortcut on a Mac/iPhone and verify native Notes/Reminders creation and completion receipts.
4. Run controlled provider acceptance with a non-critical mailbox: sync, full thread, read/unread, Trash, reply, forward and outbound send.
5. Keep private-email AI disabled until commercial integration approval, compliant runtime/token architecture and explicit user consent are in place. Do not add paid API fallbacks.
6. Complete an off-device encrypted backup/restore drill and independent security review.

---

# Email Assistant — Continuation Handoff

**Last reviewed:** 28 December 2026 (Asia/Kolkata)  
**Repository:** https://github.com/mehulmanugupta1994-beep/email-assistant  
**Default branch:** `main`

## Latest verified checkpoint — 28 December 2026

- Current `main` is `7f99a55011977c73e36651546840ffb95ae083b2`, containing merged PRs #89–#91. PR #89's Gmail OAuth state-consumption fix passed PR CI run #585 and post-merge CI run #586; backend/PostgreSQL, frontend, shell, backup/restore, Drive helper compilation and Docker validation all passed.
- PR #91 GitHub Pages workflow run #131 (run ID `52248408491`) is now complete: build, artifact upload and deployment jobs all succeeded.
- Render deployment `dep-dcp10861egvs73c6ss3g` for the current main commit is confirmed `live`; Render event history records successful build and deployment at 07:31:48 UTC on 28 December 2026.
- **Live background worker evidence:** GitHub Actions scheduled mailbox run #268 (run ID `52251961451`, 07:55:45–07:57:05 UTC) completed successfully. The required Neon and field-encryption secrets were present, dependencies installed, and `python -m app.worker --scheduled-once` ran. Logs show one scheduled sync job queued, then job #160 for iCloud account #1 completed on attempt 1; the worker finished after processing one job. This verifies a real scheduled iCloud sync job completed, not merely that the workflow YAML passed.
- The scheduled worker's AI background summary flag was explicitly false; Groq and Cloudflare AI were disabled. The successful mailbox run did not use AI or send email.
- Render environment-variable name audit (values were not retrieved) shows the service has Neon, field encryption and Gemini configuration keys, but does not list `GITHUB_WORKER_TOKEN`, `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET`. Gmail OAuth remains unconfigured on Render. The GitHub Actions worker is operational without Render dispatch; the missing dispatch token only affects immediate Sync Now worker triggering from the Render web service.
- GitHub currently reports no open pull requests and no open issues.
- No email was sent during this verification. The scheduled worker's completed sync is not a full acceptance test of read/unread, Trash, full-thread retrieval, reply, forward or outbound send.

## Remaining owner-side acceptance blockers

1. Add the repository-scoped GitHub Actions worker-dispatch token directly to Render (Actions: Read and write). Never paste it into chat or Git.
2. Configure Gmail OAuth client ID/secret and callback URI if Gmail connectivity is required.
3. Install/enrol the Apple Shortcut on a Mac/iPhone and verify native Notes/Reminders creation.
4. Run live provider acceptance using a non-critical mailbox: sync, read/unread, Trash, full thread, reply, forward and outbound send.
5. Obtain approval and confirm a compliant architecture before enabling any commercial AI integration. Private-email AI remains disabled by default and fail-closed; do not add paid API fallbacks.
6. Perform an off-device encrypted backup and non-production restore drill, and complete independent security review.

## Historical project record

The previous handoff content follows and is retained as historical implementation context. Its older checkpoint dates, deployment IDs and statuses are superseded by the PR #88 checkpoint above.

---

# Email Assistant — Continuation Handoff

**Last reviewed:** 28 December 2026 (Asia/Kolkata)  
**Repository:** https://github.com/mehulmanugupta1994-beep/email-assistant  
**Default branch:** `main`

This file is the durable handoff for continuing development when a ChatGPT conversation reaches its length limit. The repository specifications remain the source of approved product requirements: `docs/functional-spec.md`, `docs/architecture.md`, and `docs/ui-spec.md`.

## Latest verified checkpoint — 28 December 2026

- PR #83 is merged into `main` as `9727860a2aea1dd08814d2675ffcfa5f884e1eee`. It replaces blocked-content depth counters with tag-aware stacks in both HTML sanitisation and plain-text extraction, and handles void blocked tags without suppressing subsequent email content.
- GitHub Actions CI run #572 for PR #83, commit `d9cbdf83f4a020bb37f39ba0985689159420b929`, completed successfully. Backend compilation, backend tests including PostgreSQL integration, frontend build/session tests, shell validation, backup/restore, Google Drive helper compilation and Docker image build passed.
- Render deployment for `9727860a2aea1dd08814d2675ffcfa5f884e1eee` is currently `build_in_progress`; do not describe this commit as live until Render reports `live` and health checks pass.
- PR #82 remains merged as `8c8dbc18c115059344c01f9ee57ac0e9600b096e`; its Render deployment was confirmed live before PR #83.

- PR #87 is merged into `main` as `1f5ea7f80f8012e40597e0ce92ee226dce34f05b`. It makes iCloud Trash reconciliation and Sent-folder import fail safely on non-OK or malformed FETCH responses instead of silently skipping messages. Empty successful FETCH responses remain tolerated for messages expunged between SEARCH and FETCH.
- GitHub Actions CI run #52233627346 for PR #87 completed successfully. Backend compilation and tests (including PostgreSQL integration), frontend build/session tests, shell validation, backup/restore, Drive helper compilation and Docker image build all passed.
- Render deployment `dep-dcovtrs9v7es73e20v50` for PR #87 commit is `live` (finished 28 December 2026 at 06:17:55 UTC). Render service is configured to auto-deploy commits from `main`; verify the live health endpoint before treating provider operations as accepted.
- No mailbox contents were accessed and no email was sent during PR #87 development. Live iCloud/Gmail provider acceptance remains outstanding.

This section supersedes older deployment and commit references elsewhere in this handoff. Historical sections below are retained for context.

- The Apple Shortcuts setup-guide URL fix (`23eb92c7e7b7b1fcee330282a19638ffb660ad51`) remains included in the history of `main`. The prior stale link pointed to an old GitHub account; the corrected URL now points to this repository's `docs/apple-shortcuts-setup.md`.
- CI run #562 for the Apple Shortcuts URL fix passed all validation steps. The later PR #83 CI run #572 also passed all validation steps.
- Render deployment for PR #82 (`8c8dbc18c115059344c01f9ee57ac0e9600b096e`) was confirmed live. The latest PR #83 merge deployment is still building at this checkpoint; verify its final status and `/api/health` before claiming it live.
- Render service `email-assistant-mehul` remains connected to `main` at https://email-assistant-mehul.onrender.com on the Free plan in Singapore. Render's existing live application deployment before these documentation/link commits was healthy; repeated `/api/health` requests returned HTTP 200.
- README.md was rewritten to remove stale worker instructions and now accurately describes the seven two-hour IST mailbox slots, durable Sync Now queue, Render/GitHub Actions production path, AI consent controls, provider limitations and no-paid-fallback rule.
- CHECKLIST.md was refreshed to 24 December 2026 and records the per-user AI consent implementation and current deployment/acceptance boundaries.
- PR #81 is merged. It adds two independent, persisted, default-off user permissions: Gemini processing of private email and external AI provider processing of private email. Missing settings fail closed. The backend checks consent for direct email assistance, attachment extraction/summarisation, mailbox natural-language search, linked conversations and scheduled background enrichment. Global provider flags remain additional restrictions. Existing approval-before-send behavior is unchanged.
- GitHub Actions scheduled mailbox-sync run #238 (run ID `51498727401`) on 24 December 2026 completed successfully against the then-current main commit. Its scheduled-slot/job-processing step succeeded. This workflow result alone is not evidence that a new mailbox import occurred during that particular run.
- The Render service's environment-variable name list currently does not include `GITHUB_WORKER_TOKEN`, `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET`. The direct GitHub Actions dispatch path therefore remains unavailable until the owner adds the fine-grained GitHub token directly in Render Environment. Required token permission: Actions: Read and write, scoped only to this repository. Never paste it into chat, Git, issues or logs.
- Gmail OAuth remains unconfigured in the Render service because the Google OAuth client ID and secret are absent. Configure the OAuth Web client and callback URI in Render and the corresponding GitHub Actions secrets before treating Gmail OAuth refresh as production-ready. iCloud remains the active provider path.
- PR #79 was closed unmerged as superseded. PR #83 has now been merged; check the repository for any newer open pull requests before starting another slice.
- No mailbox contents were accessed and no email was sent during this development/checkpoint work.

## Product decisions to preserve

- Private, single-user Email Assistant. Public source code does not mean public mailbox data or a public service.
- React + TypeScript frontend; FastAPI backend; Neon PostgreSQL for persistent application data.
- iCloud Mail via IMAP/SMTP and Gmail via Google OAuth/Gmail API.
- Background mailbox sync is independent of the browser/Mac, with scheduled sync slots every two hours from 08:00 through 20:00 Asia/Kolkata (08:00, 10:00, 12:00, 14:00, 16:00, 18:00 and 20:00).
- Reply All is the default. From remains the source account. Every send requires approval of the final saved draft. Uncertain sends must never be blindly retried.
- Forward is a separate saved draft and send flow. It defaults to the source account, includes the original message text, optionally includes original attachments (25 MB aggregate limit), sends outside the source thread and requires explicit approval. Provider acceptance does not prove final delivery.
- Opening an email detail may mark that exact provider copy read only after provider confirmation. Background sync and hidden-original viewing must not silently change read state.
- No proactive notifications.
- App-managed AI conversations are separate from normal ChatGPT conversations and memories.
- No additional AI/API spend: do not configure API billing, paid model fallbacks, ChatGPT credits or automatic credit purchases.
- Delegated task concurrency limit is three; dependencies, priority, deadlines and checkpoints are governed by the functional specification.
- User actions that require account access or device interaction remain visibly pending; independent implementation work continues.

## Current implementation

### Built in the repository

- Responsive four-section dashboard: Inbox, Follow-ups, AI Assistant, Accounts & Settings.
- Single-user login and encrypted provider credentials.
- iCloud mailbox connection, initial 90-day import and resumable sync.
- Gmail OAuth/API integration code; OAuth Web client credentials and callback configuration still need real-account setup.
- Incremental sync and provider message identity/deduplication.
- Provider-confirmed read/unread and Trash operations.
- Per-email card controls for View Original, Prepare Reply, Mark Read/Unread, Delete, app-only Block Sender, Summarise Entire Thread and Ask a Question. AI-only actions clearly state that the commercial integration is pending.
- On-demand full provider-thread retrieval for iCloud/Gmail, including available original Sent messages and chronological ordering; provider scan diagnostics identify incomplete or uncertain coverage.
- Reply All draft creation/editing and explicit send approval; uncertain send protection.
- New outbound composer with mandatory From account selection, internal draft persistence, final send approval and uncertain-send protection.
- Separate forward draft persistence, editing, optional source-attachment inclusion, source-account locking, explicit approval and uncertain-send protection; Gmail forward MIME has a regression test to ensure it does not reuse the original thread ID.
- Neon-backed sync jobs, retry/backoff, stale-job recovery and singleton worker lease.
- Cloud Run deployment script, one-shot Cloud Run Job and Cloud Scheduler setup (prepared, not deployed or verified).
- Manual Sync Now and first account import commit durable sync jobs and request immediate Cloud Run worker execution using the dashboard runtime service identity; the 15-minute Scheduler trigger remains the fallback.
- The 15-minute Cloud Scheduler cadence is intentionally a worker wake-up/recovery interval, not an email-review interval. The worker syncs only at the saved two-hour slots from 08:00 through 20:00 IST, drains queued manual work and performs bounded retry/stale-job recovery.
- Follow-ups API plus dashboard filters and controls: All, Action Required, Awaiting Response, overdue state, open linked source email, manual creation from the Follow-ups page or selected email, edit, snooze, mark complete and remove tracking item without changing the email.
- Original attachment listing, source-provider view/download and safe MIME handling, with an integration test confirming attachment viewing does not mark the email read.
- App-managed email-thread linking with one-time history backfill, per-message deduplication, automatic append on subsequent mailbox syncs, and unlink/relink history retention.
- Apple Notes/Reminders device enrolment and command queue, including idempotency, device polling/leases and completion receipts.
- Initial authentication hardening: persistent lockout after five failed attempts for 15 minutes, plus production Origin validation for browser state-changing requests; Apple Shortcut token routes retain separate device-token authentication.
- Per-user AI consent controls merged in PR #81. Gemini and external-provider permissions are separate, persisted, default off, and checked before private email content is processed. Provider credentials or global feature flags do not override the user's explicit consent.
- Worker retry ownership fix merged in PR #78: a worker returns after requeueing so the database-claiming dispatcher owns subsequent attempts, preventing concurrent duplicate provider calls.

### Intentionally not active yet

- AI current-message and entire-thread summaries, AI-generated reply drafting, Ask a Question responses, automatic priority assessment, automatic follow-up extraction/updates, attachment-content analysis, and delegated AI task execution remain blocked pending a compliant, approved commercial integration and explicit user consent.
- Even with the new per-user switches, global Gemini/background and external-provider flags are additional gates. Do not enable AI processing or send private email content to a provider merely because a key is configured.
- The Apple Shortcut itself has not been installed/enrolled and tested against a live Mac/iPhone; the server-side command queue alone does not create native Apple Notes or Reminders.
- Google Cloud Run dashboard/API, one-shot worker and Cloud Scheduler are prepared but not deployed or verified. Render is the live web application deployment.
- Real-provider acceptance of read/unread, Trash, full thread retrieval, reply, forward and outbound sending still requires a controlled user-led test with a non-critical mailbox.
- Attachment AI extraction/analysis and Office-format previews are not implemented.

## Production and worker configuration

- Render service: `email-assistant-mehul`; URL: https://email-assistant-mehul.onrender.com; service ID: `srv-dbu1d4t6e07s73bgu5tg`; branch: `main`; plan: Free; region: Singapore.
- Latest confirmed live deployment: `dep-dcovtrs9v7es73e20v50`; commit: `1f5ea7f80f8012e40597e0ce92ee226dce34f05b` (PR #87). Render reported this deployment `live` at 06:17:55 UTC on 28 December 2026.
- Required GitHub worker-dispatch secret is missing from Render. Add a repository-scoped fine-grained token directly in Render with Actions: Read and write. Do not transmit or store it in Git.
- Gmail OAuth client ID and secret are missing from Render and the scheduled worker secrets. Set them up only if Gmail connectivity is required.
- The scheduled GitHub Actions workflow is the current independent worker fallback. Its cadence checks the configured two-hour IST slots. A successful workflow run does not by itself prove a message was imported or a provider action succeeded.
- The Render environment-variable listing exposes names only and excludes variables inherited from linked environment groups; verify linked groups in the Render dashboard if a required key appears absent.
- No live mailbox tests or outbound sends were performed in this checkpoint.

## AI integration and licensing blocker

The official Sign in with ChatGPT commercial-app path requires eligibility/approval and user authorisation. The official open-source Sign in with ChatGPT DevKit is under a Noncommercial License and must not be embedded or deployed for this business-use Email Assistant. The current Terms also impose requirements around local, user-controlled persistence of persistent authentication tokens and the runtime used for plan requests. Do not assume a managed remote Render/Cloud Run worker can store such tokens.

- Request OpenAI commercial-integration approval and obtain written confirmation that this single-user business-email app qualifies, which runtime model is approved, and how user-controlled token persistence can work with the laptop-off requirement.
- Until approval and a compliant architecture are confirmed, keep AI tasks blocked with a clear reason.
- Do not persist Sign in with ChatGPT access/refresh credentials in Neon, Google Secret Manager, source control, URLs or logs.
- Do not work around approval or licence requirements by copying SDK code or moving protected credentials through undocumented methods.
- No OpenAI API billing, credits or paid model fallback may be enabled.

References:
- https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- https://openai.com/form/sign-in-with-chatgpt/
- https://github.com/openai/sign-in-with-chatgpt-devkit
- https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/LICENSE
- https://developers.openai.com/siwc/token-sharing-open-source/self-hosted-vms

## Owner actions — leave pending until completed

1. **GitHub worker dispatch:** add the fine-grained repository-scoped GitHub token directly in Render Environment with Actions: Read and write. Never paste the token in chat or commit it.
2. **Gmail (only if required):** create a Google OAuth Web client, add the exact callback URI for the deployed app, and configure the client ID/secret in Render and the scheduled GitHub Actions secrets.
3. **Google Cloud deployment (optional alternative):** confirm/create the Google Cloud project, attach billing, review costs and create a budget alert, then run `bash scripts/deploy-cloud-run.sh` from the repository root in Google Cloud Shell or a machine with `gcloud`. Enter Neon URL and dashboard login only in private terminal prompts. Do not describe Cloud Run as live until the service, worker job, scheduler and health checks are verified.
4. **Live acceptance:** sign into the deployed dashboard, connect a non-critical test iCloud mailbox and/or Gmail account, run Sync Now, verify messages, read-state, Trash and a test reply to an address you control. The app has not passed live provider acceptance until this is done.
5. **Apple Notes/Reminders:** create/install the private Shortcut, enrol the Mac/iPhone, and verify native Note/Reminder creation and receipts end to end.
6. **Commercial AI access:** submit the OpenAI commercial-integration interest form and obtain written approval/architecture requirements before resuming AI integration.

The assistant should continue code, tests and documentation that do not require these actions. Do not stop independent work while any owner action is pending.

## Next engineering priorities

1. Review the functional specification and tests against the newest main branch; continue the next independent, non-provider-dependent implementation slice.
2. Obtain written OpenAI commercial-integration approval and its supported remote-hosted token/usage architecture; until then, keep all AI actions blocked and do not add a paid API fallback.
3. Add the GitHub worker-dispatch token in Render and validate immediate Sync Now dispatch without exposing the token.
4. Configure Gmail OAuth only if required.
5. Connect a non-critical iCloud mailbox and perform live acceptance of sync, full thread retrieval, read/unread, Trash, reply, forward and outbound send workflows.
6. Create/install the private Apple Shortcut, enrol the Mac/iPhone, and verify native Note/Reminder creation and receipts end to end.
7. Complete database backup/restore tests, independent security review, provider acceptance and public-source security/licence review before relying on critical business email.

## CI and release discipline

- GitHub Actions CI should run backend tests, frontend production build, deployment-script syntax and the combined Cloud Run Docker image.
- A passing CI run proves the tested code builds; it does not prove deployment, Neon connectivity, mailbox credentials, OAuth approval or actual email delivery.
- After each code change, inspect the newest CI run and only describe it as passing when GitHub reports success.
- Keep secrets, personal email content, attachments, database dumps, logs and provider credentials out of Git.

## Historical checkpoint — 23 December 2026

Older status notes and PR references below this date may be superseded by the latest verified checkpoint above. Retain them as historical context only, not as current production state.
