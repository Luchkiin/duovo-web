"""Finished texts for the support page (and, once it is finished, the privacy page), in Swedish and English.

This file is in the public repository: only finished text belongs here. tools/check-public.py fails if it contains
the draft markers for undecided parts. The privacy text stays in drafts/pages.py (gitignored) until every part is decided and verified
(planning/Integritet-Beslutsordning.md §8, decision 1.9); then it moves here as PRIVACY and LEGAL_STAGE in build.py
becomes "live". Content decided by Lucas 2026-12-12 (L4/L5).
{contact} is replaced with the contact address by build.py; {privacy} with the link to the privacy page.
Each FAQ answer is (question, answer, sentence that links to the privacy page or None). The last part is left out
while the privacy page isn't published.
"""

PRIVACY = None  # moved here from drafts/pages.py when the text is final

SUPPORT = {
    "sv": dict(
        title="Support – Duovo",
        description="Hjälp och kontakt för Duovo.",
        h1="Support",
        lede="Har du en fråga om Duovo eller har något inte fungerat? Hör av dig.",
        contact_heading="Kontakt",
        contact="Mejla {contact}.",
        faq_heading="Vanliga frågor",
        faq=[
            ("Hur loggar jag in?",
             "Skriv din e-postadress i appen, så får du en kod på sex siffror. Skriv in koden i appen.", None),
            ("Jag fick ingen kod.",
             "Titta i skräpposten. Efter en minut kan du trycka på <strong>Skicka koden igen</strong>.", None),
            ("Hur raderar jag mitt konto?",
             "I appen: <strong>Profil → Integritet &amp; data → Radera konto</strong>. Du kan behöva bekräfta med en ny kod.",
             "Läs mer under <a href=\"{privacy}\">Integritet</a>."),
        ],
    ),
    "en": dict(
        title="Support – Duovo",
        description="Help and contact for Duovo.",
        h1="Support",
        lede="Got a question about Duovo, or did something not work? Get in touch.",
        contact_heading="Contact",
        contact="Email {contact}.",
        faq_heading="Common questions",
        faq=[
            ("How do I sign in?",
             "Enter your email address in the app and you'll get a six-digit code. Type the code into the app.", None),
            ("I didn't get a code.",
             "Check your spam folder. After a minute you can tap <strong>Resend code</strong>.", None),
            ("How do I delete my account?",
             "In the app: <strong>Profile → Privacy &amp; data → Delete account</strong>. You may need to confirm with a new code.",
             "Read more under <a href=\"{privacy}\">Privacy</a>."),
        ],
    ),
}
