# Official recruitment data governance

## Purpose

BAOS keeps recruitment dates useful without creating false certainty. This
policy governs every date, source URL, and calendar event in the recruitment
pipeline.

## Accepted sources

Only first-party sources owned by a registered recruiting body are accepted:

- Official recruitment/career pages
- Official notifications, advertisements, corrigenda, and calendars
- Official result or call-letter notices when they explicitly confirm a date

Every source URL is validated against the body’s configured official domains.
Third-party job portals, coaching sites, social media posts, and unofficial PDF
mirrors cannot introduce a BAOS recruitment date.

## Date-confidence taxonomy

| Stored value | Calendar representation | Meaning |
| --- | --- | --- |
| `official_confirmed` | `STATUS:CONFIRMED` | A complete date is stated in an official source without being labelled tentative. |
| `official_tentative` | `STATUS:TENTATIVE`, title prefix `TENTATIVE -` | A complete date is stated by the recruiting body but labelled tentative or subject to change. |
| Awaiting Official Notification | No dated event | No complete official date has been published. |

Month-only timelines are not converted to arbitrary first/last dates. They stay
in source notes until a complete day is officially published.

## Update protocol

1. Confirm the recruiting body and official domain.
2. Read the primary notification, including corrigenda.
3. Record the exact URL and classification for each date.
4. Update the reviewed seed data and add or update a test.
5. Regenerate calendars and run validation.
6. Preserve the old source in version-control history and release manifests.

The live source checker only records availability and content fingerprints. A
changed fingerprint prompts review; it does not automatically parse or publish a
date.
