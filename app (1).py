from email import message_from_string
from email.utils import parseaddr

import streamlit as st

st.set_page_config(page_title="HeaderCheck", page_icon="🔍", layout="centered")

SAMPLE = """Return-Path: <bounce@randommail.com>
Authentication-Results: mx.example.com; spf=fail; dkim=none; dmarc=fail
Received: from unknown (203.0.113.5) by mx.example.com
From: My Bank <support@mybank.example>
Reply-To: helpdesk@randommail.com
Subject: Urgent: verify your account"""


def load_sample():
    st.session_state.raw = SAMPLE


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


st.title("🔍 HeaderCheck")
st.caption("Check an email header for common signs of spoofing. Nothing you paste is stored.")

with st.expander("How do I get the header?"):
    st.write("In Gmail, open the email, click the three dots, then **Show original**, and copy the text at the top.")

st.text_area("Paste email header", height=220, key="raw")
col1, col2 = st.columns([1, 1])
col1.button("Analyze header", type="primary", use_container_width=True, key="go")
col2.button("Try a sample", on_click=load_sample, use_container_width=True)

if st.session_state.get("go"):
    details, warnings = analyze(st.session_state.raw)
    if details["From"] == "Not found":
        st.error("No From line found. Paste the full header, starting from its first line.")
    else:
        if warnings:
            st.error(f"{len(warnings)} warning(s) found")
        else:
            st.success("No warnings from these checks. This does not prove the email is safe.")

        st.subheader("Authentication")
        c1, c2, c3 = st.columns(3)
        for col, name in zip([c1, c2, c3], ["SPF", "DKIM", "DMARC"]):
            status = details[name]
            icon = {"pass": "✅", "fail": "❌"}.get(status, "➖")
            col.metric(name, f"{icon} {status}")

        if warnings:
            st.subheader("Why this looks suspicious")
            for warning in warnings:
                st.warning(warning)

        st.subheader("Header details")
        shown = {k: str(v) for k, v in details.items() if k not in ("SPF", "DKIM", "DMARC")}
        st.table({"Field": list(shown), "Value": list(shown.values())})

        report = "Email Header Report\n\n"
        report += "\n".join(f"{k}: {v}" for k, v in details.items())
        report += "\n\nWarnings:\n" + ("\n".join(warnings) or "None from these checks")
        st.download_button("Download report", report, "report.txt")

      

