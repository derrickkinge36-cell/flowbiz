"""Every word of public website copy lives here, with a review status.

Edit this file to change the site. Rules:
- Each block has "status": DRAFT, READY FOR DERRICK, NEEDS PROFESSIONAL REVIEW, APPROVED or RETIRED.
  Only Derrick moves a block to APPROVED. A material edit to an APPROVED block sets it back to DRAFT.
- Never type a contact detail, price, client name, testimonial, statistic or result here unless Derrick
  has approved that exact item. Leave the value as None and the site shows "Not set yet".
- Sources: docs/sales/10_LANDING_PAGE_AND_PROFILE_COPY.md, docs/sales/04_*_onepager_*.md,
  docs/sales/08_OBJECTIONS_FAQ.md, docs/playbook/06_BRAND_VOICE_AND_CLAIMS.md, services/packs.py.

The internal page /site-content/ (login required) lists every block and its status.
"""

DRAFT = "DRAFT"
READY = "READY FOR DERRICK"
PRO = "NEEDS PROFESSIONAL REVIEW"
APPROVED = "APPROVED"
RETIRED = "RETIRED"
STATUSES = [DRAFT, READY, PRO, APPROVED, RETIRED]

BRAND = {
    "status": DRAFT,
    "name": "FLOWBIZ",  # text wordmark; no approved logo exists
    "tagline": "Better systems, better business.",
    "legal_name": None,  # APPROVE after business registration (readiness item C-012)
    "registration": None,
}

# Contact details. None means "not set": the site never invents these.
CONTACT = {
    "status": DRAFT,
    "email": None,
    "phone": None,
    "whatsapp": None,
    "location": None,
    "booking_link": None,
    "hours": None,
    # The form stays disabled until every item below is approved AND form_enabled is set to True.
    # Even then, this build has no code that stores or sends form data; that is a separate, reviewed change.
    "form_enabled": False,
    "form_destination": None,  # where an enquiry would go (inbox, CRM, etc.)
    "privacy_notice_url": None,  # needs counsel (readiness item C-002)
    "consent_text": None,  # needs counsel
    "retention_rule": None,  # how long enquiries are kept, then deleted
    "security_review": None,  # who checked transport, spam protection and storage, and when
}

HOME = {
    "status": DRAFT,
    "eyebrow": "For small and medium businesses in Kenya",
    "headline": "Better systems, better business.",
    "lede": ("We help Kenyan businesses follow through on enquiries, prospects and customer admin, "
             "with every message approved by you."),
    "cta_label": "Start a conversation",
    "secondary_cta_label": "See how it works",
    "promises_title": "What you can count on",
    "promises": [
        ("You approve every message", "We prepare drafts. You check the exact words, the recipient and the channel before anything goes out."),
        ("A person sends it", "Messages go from your own accounts, sent by a person, never by an automated system acting on its own."),
        ("We measure first", "We record a baseline from your own records before the work starts, so any change can be checked."),
        ("Honest reports", "Weekly reports show what your records show, including what we could not measure."),
    ],
    "wont_promise": "We won't promise sales, meetings, rankings or results. Outcomes depend on your team and your market.",
    "flow": [
        ("We prepare a draft", "A reply, follow-up or outreach message, checked by a person."),
        ("You approve it", "The exact words, the recipient and the channel."),
        ("A person sends it", "From your own account. Then we record it."),
        ("We report what happened", "Against a baseline from your own records."),
    ],
    "services_eyebrow": "Services",
    "services_title": "Follow-through, without losing control",
    "services_intro": ("Customers can slip away in small gaps: an enquiry nobody answered, a prospect nobody followed up, "
                       "a review nobody replied to. We help you close those gaps."),
    "approach_eyebrow": "Our approach",
    "steps_eyebrow": "How it works",
    "steps_title": "Seven steps, the same every time",
    "steps_link": "See all seven steps",
    "demo_eyebrow": "See it first",
    "demo_title": "Walk through a fictional example",
    "demo_text": ("The demo uses a made-up business to show the records, the approval checks and the draft report a client "
                  "would get. Nothing in it is a client result."),
    "demo_cta": "Take the guided tour",
    "demo_secondary": "Browse the demo",
    "final_title": "Start with a 30-minute conversation",
    "final_text": "Tell us how things work today. If there's a fit, we'll suggest a small, time-limited pilot with clear exit terms.",
}

# Headings and labels used on the other pages.
PAGES = {
    "status": DRAFT,
    "services": {"eyebrow": "Services", "title": "What we help with",
                 "lede": "Each service starts with a conversation and a baseline, runs as a time-limited pilot, and keeps you in control of every message.",
                 "fit_label": "A good fit if", "more_label": "How it works",
                 "price_note": "Pricing is agreed after we understand your situation. We don't publish prices yet."},
    "service": {"back": "All services", "eyebrow": "Service", "addon_eyebrow": "Bonus add-on", "addon_tag": "Add-on",
                "cta": "Start a conversation", "demo_cta": "See the fictional demo", "fit_title": "A good fit if",
                "how_title": "How it works", "get_title": "What you get", "measure_title": "What we measure",
                "measure_intro": "A baseline first, then these, counted from your own records:",
                "control_title": "You stay in control",
                "control_text": ("We prepare drafts. You approve the exact message, recipient and channel. A person sends it from "
                                 "your own account and records it. Any edit needs a fresh approval."),
                "not_do_title": "What we don't do", "not_promise_label": "What we don't promise."},
    "how": {"eyebrow": "How it works", "title": "Seven steps. You approve at every one that matters.",
            "ai_label": "About software assistants.", "cta": "Start a conversation", "demo_cta": "See it in the fictional demo"},
    "about": {"eyebrow": "About", "title": "Founder-led. Human-reviewed.", "founder_title": "The founder",
              "name_title": "Why \"FLOWBIZ\"",
              "name_text": "Good follow-through is a system, not a heroic effort. We help you build one you can run.",
              "principles_title": "How we work"},
    "faq": {"eyebrow": "FAQ", "title": "Straight answers", "lede": "If your question isn't here, ask it in the first conversation.",
            "cta": "Start a conversation"},
    "contact": {"eyebrow": "Start a conversation", "title": "Tell us what's getting missed", "reach_title": "Reach us",
                "form_legend": "Enquiry form", "form_off": "This form is switched off. It cannot send or store anything.",
                "submit_off": "Send (switched off)"},
    "nav": {"services": "Services", "how": "How it works", "about": "About", "demo": "Demo", "faq": "FAQ",
            "cta": "Start a conversation"},
}

# Public service pages. "public": False keeps a service out of navigation and returns "not found".
SERVICES = [
    {
        "slug": "whatsapp-conversion",
        "status": DRAFT,
        "public": True,
        "name": "WhatsApp enquiry follow-up",
        "short": "WhatsApp enquiries that don't go cold.",
        "summary": ("We map how enquiries are handled today, write a response library with you, and set up "
                    "follow-up and handoff rules inside your own WhatsApp Business setup."),
        "fit": ["You get a steady flow of enquiries on WhatsApp.", "You or your staff answer by hand.",
                "Follow-up is not consistent.", "You can share an anonymised sample of past enquiries."],
        "steps": ["Map the enquiry journey and your hours.", "Agree the baseline and how each measure is counted.",
                  "Design qualification questions, a response library, handoff and follow-up rules.",
                  "Check the library together. You approve it.", "Your team sets up your own tools, with our guidance.",
                  "Run a pilot on an agreed segment and dates.", "Review exceptions and feedback, then report."],
        "you_get": ["Enquiry journey map", "Measure definitions and a baseline", "Response library, approved by you",
                    "Handoff and follow-up rules", "Pilot report"],
        "measures": ["Median first response time", "Follow-up completion", "Qualified enquiries",
                     "Orders or bookings from enquiries (where your records show them)"],
        "not_do": ["We don't run your WhatsApp account or send live messages.", "No bulk broadcast campaigns.",
                   "No regulated advice (health, finance, legal).", "No fully automated replies without human oversight."],
        "not_promise": "No promised increase in sales, conversions or response times. No guarantee that WhatsApp or Meta will approve any feature.",
    },
    {
        "slug": "b2b-leads",
        "status": DRAFT,
        "public": True,
        "name": "B2B leads and appointments",
        "short": "Meetings with the right businesses.",
        "summary": ("We research companies that fit the client profile you approve, prepare personalised "
                    "message drafts for your approval, and track replies and appointments."),
        "fit": ["You sell a clear service to other businesses.", "You know who your buyers are.",
                "You have time to take meetings.", "You are willing to approve each batch and each message."],
        "steps": ["Agree your ideal client profile, exclusions, sources and channels.", "Research matching businesses.",
                  "Qualify each one, keeping facts separate from guesses.", "You review and approve each batch.",
                  "We draft messages. You approve the exact recipient, message and channel.",
                  "A person sends each message and records it.", "Track replies, honour every opt-out, and report."],
        "you_get": ["Approved ideal client profile", "Researched batches of businesses", "Message drafts, approved by you",
                    "Reply and appointment tracker", "Weekly report"],
        "measures": ["Businesses researched", "Businesses approved", "Reply rate", "Appointments held"],
        "not_do": ["No scraping and no bought lists.", "No guessing private emails or phone numbers.",
                   "No mass unsolicited messaging.", "No sectors or contacts you exclude."],
        "not_promise": "No promised number of leads, replies or meetings. No promise that any business will buy.",
    },
    {
        "slug": "maps-reviews",
        "status": DRAFT,
        "public": True,
        "addon": True,
        "name": "Google listing and reviews",
        "short": "A listing that's accurate, and reviews that get a reply.",
        "summary": ("A bonus add-on. We keep your Google Business Profile complete and accurate, watch new reviews, "
                    "draft replies for you to approve, and report the themes customers raise."),
        "fit": ["You run a local business.", "You own your Google Business Profile.", "You get reviews regularly."],
        "steps": ["Confirm you own the profile and how access works.", "Run a dated baseline audit.",
                  "Propose corrections.", "Sort reviews by theme and flag urgent ones.", "Draft replies.",
                  "You approve each one.", "A person publishes it and records it. Monthly report."],
        "you_get": ["Baseline audit", "List of corrections", "Reply drafts, approved by you", "Review themes", "Monthly report"],
        "measures": ["Profile items fixed", "Reviews replied to", "Urgent reviews escalated to you"],
        "not_do": ["No fake, bought, gated or incentivised reviews.", "We never try to remove honest negative reviews.",
                   "No fake profiles.", "No access without confirmed ownership."],
        "not_promise": "No ranking, rating or review-volume promises.",
    },
    {
        # HIDDEN. Professional-review gate (readiness item C-008). Do not set public=True or APPROVED until
        # Derrick and qualified Kenyan counsel have approved the scope in writing.
        "slug": "receivables-admin",
        "status": PRO,
        "public": False,
        "name": "Receivables admin support",
        "short": "Organised invoice records and reminders you approve.",
        "summary": ("Clerical support only: organising invoice records and preparing polite reminder drafts for you "
                    "to approve and send. Not debt collection."),
        "fit": ["You issue invoices to business customers.", "Your records of what is owed are scattered."],
        "steps": ["Agree scope with written authority.", "Organise the records you share.",
                  "Flag disputes and sensitive cases to you.", "Draft reminders for your approval.",
                  "A person sends approved reminders from your account.", "Report."],
        "you_get": ["Organised receivables list", "Reminder drafts, approved by you", "Report"],
        "measures": ["Items organised", "Reminders approved and sent by you"],
        "not_do": ["No debt collection, demand letters or negotiation.", "We never handle funds.",
                   "No changes to your accounting records.", "No success fees."],
        "not_promise": "No promise that any invoice will be paid.",
    },
]

HOW_IT_WORKS = {
    "status": DRAFT,
    "intro": "Every engagement follows the same seven steps. You stay in control at each one.",
    "steps": [
        ("Understand", "We talk about how things work in your business today: where enquiries or prospects come from, who handles them, and what gets missed."),
        ("Agree scope", "We agree in writing what we will and won't do, what data we need, how long the pilot runs and how we'll measure it."),
        ("Organise", "We set up the records and measure a baseline from your own data, keeping only what the work needs."),
        ("Prepare drafts", "We prepare the messages, replies or lists. Assistants may help us draft. A person checks every draft."),
        ("Review with you", "You review the exact content, recipient and channel. Nothing moves without your approval. Any edit needs a fresh approval."),
        ("A person acts", "A person sends or publishes the approved item from your own account, then records what was done."),
        ("Report", "We report weekly on what your records show, including what we could not measure, then decide with you whether to continue."),
    ],
    "ai_note": ("Where we use software assistants, they only prepare drafts for a person to review. They don't send "
                "messages, run your accounts or make decisions. We don't put your customer data into outside AI tools "
                "unless you agree in writing after a review of where the data goes."),
}

ABOUT = {
    "status": DRAFT,
    "intro": "FLOWBIZ is a founder-led service business. The founder works on every engagement and reviews the work before it reaches you.",
    "founder_name": "Derrick",
    "founder_bio": None,  # APPROVE: Derrick to write or approve a short bio. Do not invent history.
    "principles": [
        ("Human-reviewed", "Every message, reply and report is checked by a person before you see it, and approved by you before it goes anywhere."),
        ("Your accounts, your data", "You keep ownership of your accounts and records. We ask for the minimum data, only with your written authority, and agree when it is returned or deleted."),
        ("Measured, not promised", "We start with a baseline from your records and report honestly against it."),
        ("Start small", "A short conversation first, then a time-limited pilot with clear exit terms."),
    ],
}

FAQ = {
    "status": DRAFT,
    "items": [
        ("Will you message our customers?", "No. We prepare drafts. You or your staff approve them and send them from your own account."),
        ("Do you use AI?", "Not with your data at the moment. Any tool would only be used after you agree in writing and after a review of where the data goes. Where assistants help us, they prepare drafts for a person to check."),
        ("Is our customer data safe with you?", "We ask for the minimum data, only with your written authority. You keep your own accounts. We agree in writing how long we keep data and when we return or delete it."),
        ("What results will we get?", "We can't promise results. We measure a baseline first and report what your own records show during the pilot, including what we couldn't measure."),
        ("How much does it cost?", "Pricing is agreed after we understand your situation. We don't publish prices yet."),
        ("Can you get us more Google reviews, or remove bad ones?", "We help you reply well and keep your listing accurate. We never buy, fake or remove reviews, and we don't offer incentives for reviews."),
        ("Can you collect our debts?", "No. We don't offer debt collection."),
        ("We can do this ourselves. Why use you?", "That's true, and some businesses do. If time or consistency has got in the way, a short pilot with a baseline would show whether outside help adds anything."),
        ("Why should we trust a new business?", "Fair question. Start small: a short conversation, then a time-limited pilot with clear exit terms. You see every draft before anything happens."),
    ],
}

CONTACT_PAGE = {
    "status": DRAFT,
    "intro": "Tell us a little about your business and what's getting missed. The first conversation is about 30 minutes, and there's no obligation.",
    "fields": [("name", "Your name", "text"), ("business", "Business name", "text"),
               ("contact", "Best way to reach you", "text"), ("message", "What would you like help with?", "textarea")],
}

FOOTER = {
    "status": DRAFT,
    "line": "Drafts prepared for you. Every message approved by you. Sent by a person.",
    "note": "Demo examples on this site are fictional. No results, prices or client names are shown on this site.",
}

DEMO_PAGE = {
    "status": DRAFT,
    "intro": "Walk through each service using a fictional business. You can see the records, the checks and the draft report a client would get.",
}

# Items Derrick must settle before the site can go public. Shown on /contact/ and /site-content/.
LAUNCH_BLOCKERS = [
    ("Contact method", "An email, phone or booking link that Derrick approves for public use.", "CONTACT"),
    ("Form destination", "Where enquiries go, who reads them, and how they are protected.", "CONTACT.form_destination"),
    ("Privacy notice", "A privacy notice reviewed by counsel (readiness item C-002).", "CONTACT.privacy_notice_url"),
    ("Consent wording", "The consent text shown beside the form, reviewed by counsel.", "CONTACT.consent_text"),
    ("Retention rule", "How long enquiries are kept before deletion.", "CONTACT.retention_rule"),
    ("Security check", "Spam protection, HTTPS and storage checked and recorded.", "CONTACT.security_review"),
    ("Business name and registration", "The legal name and registration to show in the footer (C-012).", "BRAND.legal_name"),
    ("Founder bio", "A short bio Derrick writes or approves.", "ABOUT.founder_bio"),
    ("Public copy approval", "Every content block moved to APPROVED by Derrick.", "all blocks"),
    ("Hosting plan", "A written cost, security and data plan for hosting, approved by Derrick (D-008).", "deployment"),
]


def public_services():
    return [s for s in SERVICES if s["public"] and s["status"] != RETIRED]


def get_service(slug):
    for s in SERVICES:
        if s["slug"] == slug:
            return s
    return None


def service_is_public(slug):
    s = get_service(slug)
    return bool(s and s["public"] and s["status"] != RETIRED)


def all_blocks():
    """(name, status, note) for every content block, for the internal review page."""
    blocks = [("Brand and footer name", BRAND["status"], ""), ("Contact details and form", CONTACT["status"], ""),
              ("Home page", HOME["status"], ""), ("How it works", HOW_IT_WORKS["status"], ""),
              ("About and approach", ABOUT["status"], ""), ("FAQ", FAQ["status"], ""),
              ("Contact page", CONTACT_PAGE["status"], ""), ("Page headings and labels", PAGES["status"], ""), ("Demo page intro", DEMO_PAGE["status"], ""),
              ("Footer", FOOTER["status"], "")]
    for s in SERVICES:
        note = "" if s["public"] else "Hidden from the public site"
        blocks.append((f"Service: {s['name']}", s["status"], note))
    return blocks


def site_fully_approved():
    return all(status in (APPROVED, RETIRED) for _, status, _ in all_blocks())


def contact_ready():
    keys = ["form_destination", "privacy_notice_url", "consent_text", "retention_rule", "security_review"]
    has_method = any(CONTACT[k] for k in ("email", "phone", "whatsapp", "booking_link"))
    return CONTACT["status"] == APPROVED and has_method and all(CONTACT[k] for k in keys)


def form_enabled():
    # Both the explicit switch and every approval are needed. The view still has no submit handler.
    return bool(CONTACT["form_enabled"]) and contact_ready()
