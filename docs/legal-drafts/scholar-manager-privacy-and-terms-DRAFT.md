# DRAFT for owner review: Privacy Policy and Terms wording for Scholar Manager

**Status: not published.** Nothing in `app/templates/pages/privacy.html` or `terms.html` has been changed. This is a drafting aid, not legal
advice: have the wording reviewed (ideally by a lawyer familiar with your audience's countries, e.g. GDPR / UK GDPR, Pakistan's data
protection rules, Canada) before you publish. Placeholders in [brackets] need your decision.

## A. Statements in the current Privacy Policy that become inaccurate once Scholar Manager is live
1. *"We do not ask for, or store, CVs, ID numbers or payment details in this version of the site."* -> untrue: the Documents Vault stores
   uploaded files (e.g. CV, transcripts, passport scans) on our server. **Must change before launch.**
2. *"Scholarship Matcher: ... stored in your own browser."* -> still true for the Matcher, but Scholar Manager stores a profile, opportunities,
   tasks, reminders and documents **on our server**, in an account. The two must be described separately.
3. *"Scholar AI ... does not save the text of your messages ... on our server."* -> still true for Scholar AI; the Manager assistant must be
   described separately (see B.7). Manager chat messages are not saved either, but a summary of your records is sent to the AI provider.
4. Cookie Policy: add the sign-in cookie (`cs_session`, strictly necessary, up to 30 days for students).

## B. Proposed new Privacy Policy section: "Scholar Manager (accounts and your workspace)"

**1. What it is.** Scholar Manager is an optional tool for managing the opportunities you choose to apply for. It needs a free account.

**2. What we store when you use it.**
- Account: your email address, an optional display name, a password (stored only as a one-way hash), sign-in times, and whether you confirmed your email.
- Your workspace: the opportunities you add or import (title, organisation, deadline, link, notes), the requirements you enter, your profile
  details used for eligibility checks (nationality, residence, qualification, grade, subjects, age range, language test scores, experience),
  checklist tasks, reminders, and an activity history of changes you make.
- Documents: files you upload to the Documents Vault (PDF, PNG, JPEG or Word), their names, categories, descriptions, expiry dates and versions.
  **These may contain sensitive personal information such as passport details. Upload only what you are comfortable storing here.**
- Technical: your IP address is stored briefly for rate limiting (up to 2 days), and a sign-in cookie.

**3. Why.** To provide the workspace you asked for: show your opportunities, check requirements against your profile, track documents and
deadlines, and send reminders if you opt in. We do not sell this data, do not use it for advertising, and do not read your documents.

**4. Who can see it.** Only you, through your signed-in account. Documents are private and are never available by a public link. [Site
administrators can technically access the database and files on the server for maintenance and abuse handling; state your actual practice.]

**5. Email.** If email is configured on this site, we email you to confirm your address, reset your password, and, **only if you switch it on**,
to send reminders. You can switch reminders off in Settings.

**6. How long we keep it.** Until you delete it. You can delete a document, an opportunity or your whole account at any time in Settings;
deleting the account permanently removes your workspace and uploaded files from our server. Backups made before deletion may keep a copy for up
to [30] days, after which they are rotated out. [Choose and implement a backup retention period; the current backup command does not delete old backups automatically.]
Inactive accounts: [state a policy or "we do not delete them automatically"].

**7. Scholar Manager AI assistant.** When you ask the assistant a question, our server sends your question and a short summary of your own
records (for example opportunity titles, deadlines, which requirements or documents are missing; **never the contents of your documents**) to
our AI provider, Groq. We do not send your email address. If Groq is unavailable, a fallback model may answer using the question only, without
your records. We do not store the conversation. Answers can be wrong: they do not guarantee eligibility or acceptance.

**8. Your rights.** You can view and download your data (Settings -> Export my data), correct it in the app, and delete it (Settings -> Delete my
account). To exercise other rights, contact [contact email].

**9. Security.** Passwords are hashed; sessions are protected; each user can only access their own records; files are stored outside the public
web folder and delivered only to the signed-in owner. No online service can be 100% secure.

**10. Age.** [Scholar Manager is intended for users aged [16/18] or over / under 18 with a parent or guardian's permission. Decide.]

## C. Proposed additions to Terms and Conditions

**Scholar Manager.**
- *Account.* You must give a valid email address, keep your password confidential, and are responsible for activity under your account. We may
  suspend accounts used to abuse the service.
- *Your content.* You keep ownership of what you upload. You give us permission only to store and process it to provide the service to you.
  Upload only documents you have the right to use, and no unlawful or harmful files. We may remove content that breaks these terms.
- *Limits.* Files up to 5 MB each, up to 50 files and 100 MB per account, and up to 200 opportunities. Limits may change.
- *Not advice or a guarantee.* Eligibility results, readiness status and AI answers are organisational aids based only on what you enter. They are
  not advice, may be wrong or out of date, and never guarantee eligibility, admission, funding or any outcome. Always confirm requirements and
  deadlines on the official website. "Ready to Apply" does not mean you have applied. Scholar Manager never submits an application for you.
- *Reminders.* Reminders are a convenience and may be delayed or fail (for example, email not delivered). You remain responsible for meeting deadlines.
- *Availability and backups.* We aim to keep the service running and to back up data, but we do not guarantee uninterrupted service or that data
  will never be lost. Keep your own copies of important documents.
- *Premium.* "Premium Tool" is a name for this feature set. [Currently free. State if this will change.]
- *Deleting.* You can delete your account at any time; this permanently deletes your workspace and uploaded files.

## D. Decisions needed from you
1. Backup retention period and whether to add automatic pruning.
2. Whether administrators may access user documents, and under what circumstances.
3. Minimum age for accounts.
4. Inactive-account policy.
5. Whether "Premium" will become paid (changes the Terms).
6. Which jurisdictions/regulations apply (affects wording on rights, lawful basis, international transfers to the AI provider's servers).
