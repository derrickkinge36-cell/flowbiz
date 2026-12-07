"""Every word of public website copy lives here, with a review status.

Edit this file to change the site. Rules:
- Each block has "status": DRAFT, READY FOR DERRICK, NEEDS PROFESSIONAL REVIEW, APPROVED or RETIRED.
  Only Derrick moves a block to APPROVED. A material edit to an APPROVED block sets it back to DRAFT.
- Never type a contact detail, price, client name, testimonial, statistic or result here unless Derrick
  has approved that exact item. Leave the value as None and the site shows "Not set yet".
- Sources: Derrick's website spec of 7 Dec 2026 (AI agents and workflows), docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md,
  docs/playbook/06_BRAND_VOICE_AND_CLAIMS.md. The older one-pagers in docs/sales describe the legacy offer.

The internal page /site-content/ (login required) lists every block and its status.
"""

DRAFT = "DRAFT"
READY = "READY FOR DERRICK"
PRO = "NEEDS PROFESSIONAL REVIEW"
APPROVED = "APPROVED"
RETIRED = "RETIRED"
STATUSES = [DRAFT, READY, PRO, APPROVED, RETIRED]
DEMO_SCENES_STATUS = DRAFT  # website/demo_scenes.py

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
    "eyebrow": "AI agents and workflows for businesses in Kenya",
    "headline": "Better systems, better business.",
    "lede": ("FLOWBIZ designs, configures and implements AI agents and workflows for your business: a WhatsApp "
             "receptionist, lead gathering, appointment handling and honest review requests. Each one does only what "
             "you approve, hands over to your team when it should, and is tested before it goes live."),
    "cta_label": "Start a conversation",
    "secondary_cta_label": "See how it works",
    "flow": [
        ("You decide the scope", "What the agent may answer, collect and do, and when it hands over to a person."),
        ("We build and test it", "With your approved information, on fictional test data first."),
        ("You approve go-live", "Only the actions and access you have authorised are switched on."),
        ("We monitor and improve", "Logs, handoffs and errors are reviewed, and you can pause it at any time."),
    ],
    "products_eyebrow": "Products",
    "products_title": "Four systems, configured for your business",
    "products_intro": ("Each product is set up around your information, your channels and your rules. Coverage, "
                       "allowed actions, escalation and support hours are agreed for every deployment."),
    "promises_eyebrow": "How we build",
    "promises_title": "What you can count on",
    "promises": [
        ("Your rules, written down", "Before we build, we agree in writing what the system may and may not do, which data it uses and who it hands over to."),
        ("A person when it matters", "Uncertain, sensitive or unusual requests go to a named person on your team."),
        ("Tested before live", "Every system is tested on fictional data, then reviewed by you, before it touches real customers."),
        ("You can switch it off", "Every deployment has a pause, logs of what it did, and an owner for monitoring and fixes."),
    ],
    "wont_promise": "We don't promise sales, bookings, rankings or round-the-clock coverage. What a system does, and when, is agreed for each deployment.",
    "steps_eyebrow": "How it works",
    "steps_title": "From first conversation to a system you trust",
    "steps_link": "See all ten steps",
    "demo_eyebrow": "See it first",
    "demo_title": "Walk through fictional examples",
    "demo_text": ("The demo shows each product with a made-up business: a receptionist handing over to a person, leads "
                  "merged from approved sources, an appointment request, and a neutral review request. Nothing in it is a client result."),
    "demo_cta": "Open the demo",
    "final_title": "Start with a 30-minute conversation",
    "final_text": "Tell us how your enquiries, leads or bookings work today. If there's a fit, we'll suggest a small, time-limited pilot with clear exit terms.",
}

PAGES = {
    "status": DRAFT,
    "services": {"eyebrow": "Products", "title": "What we build",
                 "lede": "AI agents and workflows, configured for your business and limited to what you approve.",
                 "fit_label": "A good fit if", "more_label": "How it works",
                 "price_note": "Pricing is agreed after we understand your situation. We don't publish prices yet.",
                 "control_title": "Who decides what an agent may do?",
                 "control_text": ("You do. For each deployment we agree the use case, the information it may use, the data it may "
                                  "collect, the actions it may take, the access it needs and when it must hand over to a person. "
                                  "Anything outside that scope is not switched on. Some deployments only prepare drafts or tasks "
                                  "for your team; others may reply or record bookings on their own, if you authorise it.")},
    "service": {"back": "All products", "eyebrow": "Product", "addon_eyebrow": "Bonus add-on", "addon_tag": "Bonus add-on",
                "cta": "Start a conversation", "demo_cta": "See the fictional demo", "fit_title": "A good fit if",
                "how_title": "What it does", "get_title": "Agreed for each deployment", "measure_title": "What you'll need to provide",
                "measure_intro": "Access is only requested once the scope is agreed:",
                "control_title": "Safeguards", "not_do_title": "What it won't do", "not_promise_label": "What we don't promise."},
    "how": {"eyebrow": "How it works", "title": "Ten steps from conversation to a system you trust",
            "ai_label": "Two kinds of assistant.", "cta": "Start a conversation", "demo_cta": "See the fictional demo"},
    "about": {"eyebrow": "About", "title": "Founder-led. Practical. Overseen by people.", "founder_title": "The founder",
              "name_title": "Why \"FLOWBIZ\"",
              "name_text": "Good follow-through is a system, not a heroic effort. We build systems your team can understand, check and switch off.",
              "principles_title": "How we work"},
    "faq": {"eyebrow": "FAQ", "title": "Straight answers", "lede": "If your question isn't here, ask it in the first conversation.",
            "cta": "Start a conversation"},
    "contact": {"eyebrow": "Start a conversation", "title": "Tell us what you'd like to automate", "reach_title": "Reach us",
                "form_legend": "Enquiry form", "form_off": "This form is switched off. It cannot send or store anything.",
                "submit_off": "Send (switched off)"},
    "demo": {"eyebrow": "Demo", "title": "See how the systems behave",
             "lede": "Fictional businesses, fictional customers, fictional data. Each scene shows what the system did, why, and where a person took over.",
             "log_title": "What the system logged", "scene_label": "Fictional scene"},
    "nav": {"services": "Products", "how": "How it works", "about": "About", "demo": "Demo", "faq": "FAQ",
            "cta": "Start a conversation"},
}

# Public product pages. "public": False keeps a product out of navigation and returns "not found".
SERVICES = [
    {
        "slug": "whatsapp-ai-receptionist",
        "status": DRAFT,
        "public": True,
        "name": "WhatsApp AI Receptionist",
        "short": "Answers in-scope questions on your WhatsApp Business channel, and hands over when it should.",
        "summary": ("A configured AI receptionist for your WhatsApp Business channel. It uses information you have approved "
                    "to answer in-scope customer questions, share approved details, collect the information you allow, "
                    "and route conversations to your team when needed."),
        "fit": ["Customers ask you the same questions on WhatsApp.", "You can write down the answers you're happy to give.",
                "Someone on your team can take over handed-off chats.", "You use, or can set up, a WhatsApp Business account."],
        "does": ["Answers questions covered by your approved information.", "Shares approved details such as hours, location, services or price lists you provide.",
                 "Collects the details you allow, such as name, request and preferred time.", "Hands the chat to a named person for anything uncertain, sensitive or out of scope.",
                 "Says it is an automated assistant."],
        "agreed": ["Which questions it may answer", "What it may collect", "Which actions, if any, it may take",
                   "Escalation rules and who receives handoffs", "Support hours and monitoring", "Integrations, if any"],
        "access": ["Your WhatsApp Business Platform setup (owned by you)", "Approved answers and documents", "Named people for handoff"],
        "safeguards": ["Approved knowledge only", "Clear handoff to a person", "Pause and disable switch", "Logs of questions, answers, handoffs and errors", "Tested on fictional chats first"],
        "not_do": ["Go beyond its approved information.", "Give medical, legal or financial advice.",
                   "Make promises, discounts or commitments you haven't approved.", "Send bulk or unsolicited messages."],
        "not_promise": "It won't answer everything. Round-the-clock coverage is only offered once hosting and monitoring are confirmed for your deployment. WhatsApp's own rules and fees apply.",
    },
    {
        "slug": "b2b-lead-aggregation",
        "status": DRAFT,
        "public": True,
        "name": "B2B Lead Aggregation Workflows",
        "short": "Leads from the sources you approve, in one searchable place.",
        "summary": ("Workflows that gather business leads from sources you approve, such as your web forms, inboxes, "
                    "spreadsheets, event lists or licensed directories, and organise them in one central, searchable place."),
        "fit": ["Your leads are spread across forms, inboxes and spreadsheets.", "You sell to other businesses.",
                "You can name the sources you're allowed to use.", "Someone will review and follow up the leads."],
        "does": ["Collects leads from each approved source.", "Maps them to the fields you choose.", "Merges duplicates and shows what was merged.",
                 "Marks how fresh each lead is and where it came from.", "Flags leads for review before anyone contacts them."],
        "agreed": ["Source connectors", "Data fields", "Duplicate rules", "Freshness and retention", "Who reviews, and how"],
        "access": ["Read access to each approved source", "Confirmation that each source's terms allow this use", "Where the central list should live"],
        "safeguards": ["Approved sources only", "Source and date kept for every lead", "Review step before outreach", "Opt-outs respected", "Tested on fictional leads first"],
        "not_do": ["Scrape websites or use sources you haven't approved.", "Buy lists or guess personal emails or numbers.",
                   "Contact anyone on its own unless that is separately agreed and authorised."],
        "not_promise": "No promised number of leads, replies or sales.",
    },
    {
        "slug": "appointment-setter",
        "status": DRAFT,
        "public": True,
        "name": "Appointment Setter Agent",
        "short": "Captures appointment requests and books only under your rules.",
        "summary": ("An agent that helps manage appointment requests from the channels you approve and your calendar. It captures "
                    "the request, confirms the details, checks availability where authorised, and records the appointment "
                    "only under the rules you set."),
        "fit": ["Customers ask to book by message or form.", "Back-and-forth on times takes your team's time.",
                "You use a digital calendar, or can.", "You can write down your booking rules."],
        "does": ["Captures the request and the details you need.", "Confirms those details with the customer.",
                 "Checks availability, where calendar access is authorised.", "Records the appointment only when the calendar confirms it.",
                 "Without calendar access, prepares a draft appointment or task for a person to complete."],
        "agreed": ["Channels it listens on", "Booking rules and buffers", "Calendar access, or draft-only mode", "Confirmations and reminders", "Handoff for changes and cancellations"],
        "access": ["Your approved channels", "Calendar access, if you authorise it", "Your booking rules"],
        "safeguards": ["Never says 'booked' without calendar confirmation", "Draft-only mode by default", "Handoff for exceptions", "Logs of every request and outcome", "Tested on fictional requests first"],
        "not_do": ["Book outside your rules or hours.", "Tell a customer a slot is booked before it is confirmed.",
                   "Take payments or deposits."],
        "not_promise": "No promised number of bookings or fewer no-shows.",
    },
    {
        "slug": "google-review-system",
        "status": DRAFT,
        "public": True,
        "addon": True,
        "name": "Google Listing Review System",
        "short": "Make it easy for genuine customers to leave an honest review.",
        "summary": ("A bonus add-on. It makes it easier for genuine customers to leave an honest review, monitors new reviews "
                    "where approved access allows, and prepares reply drafts and reports for you."),
        "fit": ["You own your Google Business Profile.", "You serve customers locally.", "You want to reply to reviews consistently."],
        "does": ["Sends one neutral review request to every customer on an agreed list.", "Monitors new reviews where approved access allows, or from what you share.",
                 "Prepares reply drafts for you to approve and post.", "Reports themes customers raise."],
        "agreed": ["Who receives requests, and when", "Request wording", "Monitoring method", "Reply approval"],
        "access": ["Confirmation you own the profile", "A list of genuine customers you may contact"],
        "safeguards": ["Same request to every customer", "No incentives", "Owner approves every reply", "Follows Google's review policies"],
        "not_do": ["Ask only happy customers, or filter out unhappy ones.", "Offer incentives for reviews.",
                   "Write reviews, or ask staff to.", "Try to remove honest negative reviews."],
        "not_promise": "No ranking, rating or review-volume promises.",
    },
]

# Retired from the public offer on 7 Dec 2026. Kept for the record; internal only; pending professional review (C-008).
LEGACY = [
    {"slug": "receivables-admin", "status": RETIRED, "name": "Receivables admin support (legacy)",
     "note": "Old offer: clerical invoice records and reminder drafts. Not offered. Internal materials kept and marked legacy, pending professional review (C-008)."},
    {"slug": "human-run-follow-up", "status": RETIRED, "name": "Human-run enquiry and outreach follow-up (legacy)",
     "note": "Old offer: FLOWBIZ prepared drafts that a person sent. Replaced by the four AI agent and workflow products."},
]
# The old guided tour and per-service walkthroughs describe the legacy offer. Hidden from the public preview.
LEGACY_SHOWCASE_PUBLIC = False

HOW_IT_WORKS = {
    "status": DRAFT,
    "intro": "Every engagement follows the same ten steps. Nothing goes live until you have approved it.",
    "steps": [
        ("Discovery", "We talk about how enquiries, leads or bookings work today, and where time is lost."),
        ("Workflow mapping", "We map the current steps, the people involved and the decisions the system would touch."),
        ("Approved data and access", "We agree in writing which information, data and accounts the system may use, and what it may do."),
        ("Prototype", "We build a first version with your approved information."),
        ("Synthetic-data testing", "We test it on fictional customers and cases, including the awkward ones, before any real data."),
        ("Your review", "You try it, check the answers and handoffs, and ask for changes."),
        ("Authorised deployment", "Only the actions and access you have authorised are switched on, on the date you approve."),
        ("Monitoring", "We review logs, handoffs and errors on an agreed schedule. You can pause it at any time."),
        ("Reporting", "You get regular reports on what the system handled, handed over and got wrong."),
        ("Ongoing improvement", "Changes go through the same review before they go live. Or we close and hand everything back."),
    ],
    "ai_note": ("FLOWBIZ's own internal assistants only research, organise and draft for our team; they never contact anyone on our "
                "behalf. The systems we build for you are different: they may take the specific actions you authorise, such as "
                "replying to a customer or recording a booking, within the limits, logging and handoff rules agreed for your deployment."),
}

ABOUT = {
    "status": DRAFT,
    "intro": ("FLOWBIZ is a founder-led business that designs, configures and implements AI agents and workflows. "
              "The founder works on every engagement, from the first conversation to monitoring after go-live."),
    "founder_name": "Derrick",
    "founder_bio": None,  # APPROVE: Derrick to write or approve a short bio. Do not invent history or credentials.
    "principles": [
        ("Practical first", "We start with one workflow that costs you time, and build the simplest system that handles it well."),
        ("People stay in charge", "Every system has a named owner on your side, clear handoffs, and a way to pause it."),
        ("Your accounts, your data", "Systems run on accounts you own. We use only the data you approve, and agree when it is returned or deleted."),
        ("Tested, then trusted", "We test on fictional data, you review, and only then does anything go live."),
    ],
}

FAQ = {
    "status": DRAFT,
    "items": [
        ("Will the agent talk to our customers on its own?", "Only if you authorise it, and only within the scope we agree: which questions it answers, what it collects and when it hands over to a person. Some businesses prefer it to prepare drafts or tasks for staff instead."),
        ("Will it answer every question a customer asks?", "No. It answers from the information you approve. Anything outside that, or anything sensitive, goes to a person on your team."),
        ("Does it run around the clock?", "Only if your deployment includes confirmed hosting and monitoring for those hours. Support hours are agreed for each deployment."),
        ("Can we switch it off?", "Yes. Every deployment has a pause, and an owner on your side who can use it."),
        ("What data do you need?", "Only what the agreed workflow needs, with your written authority. We agree where it is kept, who sees it, and when it is returned or deleted."),
        ("Which AI do you use?", "That's chosen for each deployment and agreed with you, after checking where the data goes and what it costs. We don't put your customer data into any AI service without your written agreement."),
        ("Do you scrape websites for leads?", "No. Lead workflows only use sources you approve, and only where the source's terms allow it."),
        ("Can you get us more good reviews?", "We make it easier for genuine customers to leave an honest review. We never ask only happy customers, offer incentives or write reviews."),
        ("What results will we get?", "We can't promise results. We measure how things work before and after, and report honestly, including what the system got wrong."),
        ("How much does it cost?", "Pricing is agreed after we understand your situation. Platform fees, such as WhatsApp's own charges, are explained before you decide."),
    ],
}

CONTACT_PAGE = {
    "status": DRAFT,
    "intro": "Tell us a little about your business and what you'd like a system to handle. The first conversation is about 30 minutes, and there's no obligation.",
    "fields": [("name", "Your name", "text"), ("business", "Business name", "text"),
               ("contact", "Best way to reach you", "text"), ("message", "What would you like help with?", "textarea")],
}

FOOTER = {
    "status": DRAFT,
    "line": "AI agents and workflows that do only what you approve.",
    "note": "Demo examples on this site are fictional. No results, prices or client names are shown on this site.",
}

DEMO_PAGE = {
    "status": DRAFT,
    "intro": "Walk through each product with a fictional business.",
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
    ("Platform checks", "Counsel view on WhatsApp AI terms and Google review rules (C-006, C-007, C-014).", "docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md"),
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
              ("Demo scenes", DEMO_SCENES_STATUS, ""),
              ("Home page", HOME["status"], ""), ("How it works", HOW_IT_WORKS["status"], ""),
              ("About and approach", ABOUT["status"], ""), ("FAQ", FAQ["status"], ""),
              ("Contact page", CONTACT_PAGE["status"], ""), ("Page headings and labels", PAGES["status"], ""), ("Demo page intro", DEMO_PAGE["status"], ""),
              ("Footer", FOOTER["status"], "")]
    for s in SERVICES:
        note = "" if s["public"] else "Hidden from the public site"
        blocks.append((f"Product: {s['name']}", s["status"], note))
    for s in LEGACY:
        blocks.append((f"Legacy: {s['name']}", s["status"], "Not offered; internal only"))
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
