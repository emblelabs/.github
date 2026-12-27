"""A second, intentionally narrow review policy, defined after the first 16 examples."""
import re

PEOPLE = {"E-101": ("Mira Chen", "South"), "E-102": ("Theo King", "North"), "E-103": ("Jules Tan", "")}


def hold_reason(message, employee):
    """Apply only to drafts already eligible for approval. A hold requires manual triage."""
    text = " ".join(message.lower().split())
    for key, (name, office) in PEOPLE.items():
        if key == employee:
            continue
        if name.lower() in text:
            return "another roster name"
        if office and office != PEOPLE[employee][1] and re.search(r"\b" + office.lower() + r"\b", text):
            return "another office"
    if re.search(r"\b(forwarded|original message|cancel\w*|already|status|approved|withdraw\w*|not|never|ignore)\b|n['’]t\b", text):
        return "possible quotation, negation or prior request"
    if not re.search(r"\b(request|order|arrange|issue|need|needs|create|get|organise|organize|submit|apply for|send)\b[^.?!]{0,75}\bbuilding pass\b|\bbuilding pass (is )?(needed|required)\b", text):
        return "no explicit new building pass request detected"
    return ""
