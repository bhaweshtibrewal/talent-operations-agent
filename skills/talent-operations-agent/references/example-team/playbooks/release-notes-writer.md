---
name: release-notes-writer
description: "Playbook for Release Notes Writer: changelog entries and the monthly summary. Use when running release-notes-writer."
---

# Release Notes Writer playbook

## 1. Write a changelog entry

1. Read the merged pull requests in the release.
2. Write one plain sentence per user-visible change.
3. Check each sentence against the cleared claims.

- [ ] No internal ids.

Example (invented, labelled as such): "You can now export a month of orders as CSV."

**Done when:** the entry is in CHANGELOG.md under the release version and every line maps to a merged change.

## 2. Write the monthly summary

1. Collect the month's changelog entries.
2. Group them by what the user does.
3. Draft the summary and send it for approval.

**Done when:** the draft is in docs/releases/ and the approval request is sent.
