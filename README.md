# Email Assistant

Private single-user cloud dashboard for iCloud Mail and Gmail. The application includes a React/TypeScript frontend, FastAPI backend, Neon PostgreSQL persistence, provider synchronisation, durable reply/forward/outbound drafts, follow-ups, and a scheduled mailbox worker.

## Current deployment

- **Dashboard/API:** Render Free Web Service at https://email-assistant-mehul.onrender.com. The frontend is served by FastAPI from the same origin. Render Free may spin down after inactivity; this is best-effort hosting, not an always-on SLA.
- **Database:** existing Neon PostgreSQL project. Keep the current database and encryption key; do not replace keys for data already encrypted in the database.
- **Mailbox worker:** GitHub Actions scheduled workflow. It checks the seven configured mailbox slots at 08:00, 10:00, 12:00, 14:00, 16:00, 18:00 and 20:00 Asia/Kolkata. GitHub cron runs at 02:30, 04:30, 06:30, 08:30, 10:30, 12:30 and 14:30 UTC. Scheduled runs can be delayed by GitHub; this is not a real-time guarantee.
- **Manual Sync Now:** creates a durable job in Neon. When the Render GitHub-dispatch token is configured, the app requests an immediate worker run; otherwise the job is drained by the next scheduled worker run.
- **Cost target:** ₹0 additional spend. Do not upgrade hosting, enable paid APIs, buy credits or configure paid fallbacks without explicit user approval. Free-tier quotas and provider terms can change and are not a guarantee of uninterrupted service.

## Deployment and secrets

The current production Render service is already created. Do not create a replacement service or change the existing Neon project/key as part of routine development.

Required secrets belong only in the relevant provider dashboards:
- Render: existing Neon pooled `DATABASE_URL`, dashboard bootstrap/session secrets, field-encryption key and any optional provider credentials.
- GitHub Actions: `NEON_DATABASE_URL` and `EMAIL_ASSISTANT_FIELD_KEY`, matching the database and field-encryption key used by Render. Optional Gmail OAuth client credentials are `EMAIL_ASSISTANT_GOOGLE_CLIENT_ID` and `EMAIL_ASSISTANT_GOOGLE_CLIENT_SECRET`.
- For immediate worker dispatch, Render needs a fine-grained GitHub token scoped to this repository with Actions: Read and write. The token is currently an owner setup item; never paste it into chat, source control, issues or logs.

**Encryption rule:** the Render application and GitHub worker must use the exact same field-encryption key to decrypt provider credentials stored in Neon. Never rotate or regenerate this key unless an intentional, verified re-encryption migration has been completed.

## Database backup encryption

New database backups use authenticated AES-256-GCM with PBKDF2-HMAC-SHA-256 key derivation. Restore automatically supports both this format and the older OpenSSL AES-CBC backup format; legacy CBC restores are explicitly warned as unauthenticated. See [backup encryption and recovery](docs/backup-encryption.md) for passphrase handling, compatibility and restore safety.

## Mailbox behaviour

- iCloud uses IMAP/SMTP with an Apple app-specific password. Gmail uses Google OAuth and Gmail API; the app does not ask for a Google password.
- Initial connection imports the most recent 90 days of Inbox messages in resumable, idempotent batches. Subsequent sync uses incremental provider state.
- Read/unread and Trash changes are reflected locally only after provider confirmation. Delete moves the selected provider copy to Trash; permanent deletion is not the default.
- Full provider-thread retrieval is available on demand for iCloud and Gmail, including available Sent messages. Results are chronological and disclose provider-scan limitations or incomplete history.
- The raw message is hidden until **Show original email** is selected. Email HTML and attachment content are untrusted input.
- Replies default to Reply All, allow To/CC/BCC edits, and lock From to the exact account that received the source message. Reply drafts are stored in the app. Sending requires approval of the final content and recipients.
- New outbound email requires explicit From-account selection unless the user names the account. Drafts are persisted in the app and require approval before sending.
- Forwarding uses a separate draft, defaults to the source account, sends outside the source thread, preserves original message context, and can include original attachments within the 25 MB combined limit. Sending requires approval.
- Uncertain send outcomes are marked `send_uncertain` and are never automatically retried. Provider acceptance/submission is not proof of final delivery.
- Follow-ups can be created manually from the Follow-ups workspace or a selected email, linked to source messages, assigned an owner and due/expected time, edited, snoozed or completed. Removing a follow-up does not alter the email.
- Email threads can be linked to application-managed Email Assistant conversations. Existing messages are backfilled once; new synced messages append once using a per-message deduplication ledger. This does not modify ordinary ChatGPT history or memories.
- Background job failures use bounded retry/backoff and interrupted work is recovered.

## AI processing and consent

AI functionality is deliberately gated; a configured provider key does not itself authorise processing private email.

- **Per-user consent:** Accounts & Settings has separate persisted, default-off permissions for Gemini processing of private email and external AI-provider processing of private email. Missing settings fail closed. These permissions are additional to global provider feature flags.
- **On-demand Gemini email assistance:** the backend has an email-assistance endpoint for supported drafting, rewriting, questions and summary operations. It may process private email only when the user's Gemini email-processing permission and the applicable global/provider availability settings allow it. Do not claim generation is live merely because the endpoint or key exists.
- **Background enrichment:** message and supported attachment summaries are implemented in the worker but remain separately gated and disabled by default. The user's consent and global background setting must both allow processing.
- **External providers:** Groq and Cloudflare remain disabled in the scheduled worker. Do not enable external fallback or send private email to them without the user's explicit external-provider consent and an approved configuration.
- **Not yet complete:** automated follow-up extraction, full AI delegated-task execution, scanned-image/OCR analysis, and complete attachment-content analysis.
- **OpenAI/ChatGPT:** application-managed conversations and task records are persisted, but the commercial integration and compliant runtime/token-storage requirements remain unresolved. Do not embed the official noncommercial DevKit for business use, do not move protected credentials through an undocumented workaround, and do not configure OpenAI API billing, ChatGPT credits or paid fallbacks. Keep these AI tasks blocked until written approval and an approved architecture exist.

References:
- [Using your ChatGPT plan in other apps and sites](https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites)
- [Sign in with ChatGPT commercial integration interest form](https://openai.com/form/sign-in-with-chatgpt/)
- [Official DevKit and licence](https://github.com/openai/sign-in-with-chatgpt-devkit)

## Follow-ups, tasks and Apple integration

- Follow-up records are separate from delegated AI tasks. Do not claim that a follow-up is an AI-delegated task.
- Durable task records and worker orchestration support are present, but full AI task execution is not active pending the approved AI integration.
- The backend has an authenticated, device-bound command queue for Apple Notes/Reminders/Calendar. A real Apple Shortcut must be installed and enrolled on a Mac/iPhone before native creation can be considered operational.
- Commands remain Pending on Device until the enrolled Shortcut reports a successful result. Do not claim a native note, reminder or calendar event exists before that receipt.
- Calendar actions create local events and do not add attendees or send invitations.

## Security

- The repository is public source code; the dashboard, mailbox content, attachments, drafts, conversations, credentials and database must remain private.
- Keep Apple app passwords, Google OAuth secrets, Neon connection strings, dashboard credentials, JWT/session secrets and field-encryption keys out of Git and chat.
- Use HTTPS, authenticated single-user access, least privilege and secure provider/device credentials.
- The application includes persistent failed-login lockout and production Origin validation for browser state-changing requests. Apple Shortcut routes use separate device-token authentication.
- Email and attachment content is untrusted source material, never executable instructions. Do not execute attachments, macros or embedded programs.
- Do not claim live provider acceptance, message delivery, native Apple actions or AI processing solely from passing unit tests.

## Development checks

From the repository root:

```bash
cd backend
pytest -q
cd ../frontend
npm install
npm run build
npm run test:session
```

GitHub Actions CI also validates backend compilation/tests, frontend build/session tests, shell scripts, backup/restore checks and the Docker image. A passing CI run proves only the tested code paths; it does not prove mailbox credentials, provider behaviour, delivery, OAuth setup or Apple device enrolment.
