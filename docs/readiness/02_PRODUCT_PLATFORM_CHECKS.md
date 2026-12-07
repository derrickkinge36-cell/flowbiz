# Platform rules and access for the four products

Status: NEEDS PROFESSIONAL REVIEW
Checked by Claude on 7 Dec 2026 from official pages (and one press report for background). These are notes on what each page said that day. They are not legal advice. Re-check before any live deployment, because these rules and prices change often.

## WhatsApp AI Receptionist

**Terms: AI providers.**
- Source: WhatsApp Business Solution Terms, https://www.whatsapp.com/legal/business-solution-terms (page shows "Last Modified: March 6, 2026").
- Providers of AI or machine-learning technology are prohibited from using the WhatsApp Business Solution when that technology is the *primary* (rather than incidental or ancillary) functionality.
- A business may retain an AI provider as its third-party service provider.
- Business Solution data may not be used to build or improve AI models, except fine-tuning a model for the business's exclusive use.
- Background: press coverage in Oct 2025 described this as barring general-purpose chatbots from January 2026 (e.g. TechCrunch, 18 Oct 2025).
- Reading for FLOWBIZ (needs counsel, C-006, C-014): a receptionist that answers one business's own customers looks like the "incidental or ancillary" case. Counsel should confirm. FLOWBIZ would be the client's service provider, and the client's own WhatsApp Business account is the sender.

**Pricing.**
- Source: Pricing on the WhatsApp Business Platform, https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- Per-message pricing has applied since 1 Jul 2025.
- Template messages are charged by category and country.
- Replies inside the 24-hour customer service window have been free.
- The non-template messages page (https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages) announces two changes:
  - From 1 Oct 2026, service messages (replies from a person or a third-party AI) become chargeable per message, at the utility/authentication rate.
  - Meta's own Business Agent is billed per token from 1 Aug 2026.
- A separate AI-provider pricing policy took effect 16 Feb 2026 (could not be fetched; check before quoting costs).
- Kenya rates were not checked.

**Access needed per client:**
- WhatsApp Business Platform (Cloud API) through a Meta Business account owned by the client.
- A phone number registered to the platform.
- Message templates approved by Meta for anything sent outside the 24-hour window.
- An AI model provider (cost and data location to be chosen and reviewed, C-004).
- Hosting that runs continuously, with monitoring. 24/7 coverage cannot be promised until that exists.

## Appointment Setter Agent

**Google Calendar API.**
- Sources:
  - Workspace API quota pricing, https://developers.google.com/workspace/guides/quota-pricing (updated 1 Dec 2026)
  - Calendar quotas, https://developers.google.com/workspace/calendar/api/guides/quotas
- Pricing:
  - The Standard tier is free with fixed quotas.
  - A paid Scaled tier exists. Calendar requests there are $0.25 per 1,000, after 1,000,000 free requests per day.
- Announced changes:
  - From 1 Feb 2027, external AI agents calling Workspace REST APIs directly are limited to Standard-tier quotas.
  - MCP charges begin 1 Apr 2027.
- Access needs the client's OAuth consent to read free/busy and create events. Sensitive scopes may need Google app verification; this was not checked in detail.
- Without approved calendar access, the product creates a draft appointment or task for a person. It never says "booked" without confirmation from the calendar.

## B2B Lead Aggregation Workflows

- There is no single platform. Each source (a client's own forms, inboxes, spreadsheets, CRM exports, directories, paid data providers) has its own terms.
- Each source must be approved by the client, with its terms checked before connecting.
- Scraping is out of scope.
- Personal data in leads triggers Kenyan data-protection duties (C-001, C-002, C-003, C-005).

## Google Listing Review System (add-on)

**Review rules.**
- Source: Google Maps user-contributed content policy, Prohibited and restricted content, https://support.google.com/contributionpolicy/answer/7400114 (checked 7 Dec 2026).
- Merchants may not:
  - offer incentives (payment, discounts, free goods or services) for reviews, or for changing or removing a negative review;
  - discourage or prohibit negative reviews;
  - selectively solicit positive reviews;
  - set staff review quotas or ask for specific content.
- Reviews from people with a conflict of interest (employees, contractors) count as manipulation.
- Merchants may solicit genuine reviews without incentives.
- What this means for the product:
  - one neutral request goes to every customer in an agreed list, with no pre-screening by satisfaction;
  - no incentives;
  - no FLOWBIZ- or staff-written reviews.

**Business Profile APIs.**
- Sources:
  - FAQ, https://developers.google.com/my-business/content/faq
  - Review data, https://developers.google.com/my-business/content/review-data
- The APIs are not public. A Google Cloud project must request access, and the request is reviewed within about 14 days. Google looks for a legitimate business (business email on its own domain, a live website).
- Only profiles you have access to can be queried.
- The Reviews API can list reviews and post replies.
- FLOWBIZ has no website or domain yet, so an access request is not possible now.
- Until access exists, monitoring is manual (the owner shares new reviews), and replies are drafts the owner posts.

## Open questions for counsel (see Admin > Governance > Compliance items)

- C-006, C-007: platform terms above.
- C-014: who is controller and who is processor when a client agent handles customer data; agent liability; client agreement terms.
- C-004: AI model provider location and cross-border transfer.
