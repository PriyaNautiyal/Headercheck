from email import message_from_string
from email.utils import parseaddr

import streamlit as st


def get_domain(value):
    """Return the part after @ in an address, or an empty string."""
    address = parseaddr(str(value))[1]
    if "@" in address:
        return address.split("@")[-1].lower()
    return ""


def analyze(raw_header):
    """Read a pasted header and return basic details and warnings."""
    msg = message_from_string(raw_header.strip())
    details = {
        "From": str(msg.get("From", "Not found")),
        "Reply-To": str(msg.get("Reply-To", "Not found")),
        "Return-Path": str(msg.get("Return-Path", "Not found")),
        "Subject": str(msg.get("Subject", "Not found")),
        "Server entries": len(msg.get_all("Received", [])),
    }
    warnings = []

    sender = get_domain(msg.get("From", ""))
    for field in ["Reply-To", "Return-Path"]:
        other = get_domain(msg.get(field, ""))
        if sender and other and sender != other:
            warnings.append(f"{field} domain ({other}) differs from From domain ({sender}).")

    # The first Authentication-Results line is normally added by your own mail provider
    auth = str(msg.get("Authentication-Results", "")).lower()
    for check in ["spf", "dkim", "dmarc"]:
        if f"{check}=pass" in auth:
            details[check.upper()] = "pass"
        elif f"{check}=fail" in auth or f"{check}=softfail" in auth:
            details[check.upper()] = "fail"
            warnings.append(f"{check.upper()} check failed.")
        else:
            details[check.upper()] = "not found"

    return details, warnings


st.title("Email Header Analyzer")
st.write("Paste an email header to look for common signs of spoofing.")
raw = st.text_area("Email header", height=250)

if st.button("Analyze header"):
    details, warnings = analyze(raw)
    if details["From"] == "Not found":
        st.error("No From line found. Paste the full header, starting from its first line.")
    else:
        st.subheader("Findings")
        for warning in warnings:
            st.warning(warning)
        if not warnings:
            st.info("No warnings from these checks. This does not prove the email is safe.")
        st.table({"Field": list(details), "Value": [str(v) for v in details.values()]})

        report = "Email Header Report\n\n"
        report += "\n".join(f"{k}: {v}" for k, v in details.items())
        report += "\n\nWarnings:\n" + ("\n".join(warnings) or "None from these checks")
        st.download_button("Download report", report, "report.txt")
