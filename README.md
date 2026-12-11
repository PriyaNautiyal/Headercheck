# HeaderCheck

A beginner-friendly tool that checks email headers for common signs of spoofing.

Built with Python and Streamlit as a learning project, with AI assistance.

**Live app:** https://headercheck-priya.streamlit.app/

## What it does

Paste a raw email header and HeaderCheck will:

- Show the SPF, DKIM and DMARC results
- Compare the From, Reply-To and Return-Path domains and warn if they differ
- Count the server entries the email passed through
- Explain each warning in plain language
- Let you download a short text report

## How to get an email header

In Gmail, open the email, click the three dots, choose **Show original**, and copy the raw text from the box below the summary table. You can also click **Try a sample** in the app to see an example.

## Run it on your computer

1. Install Python 3.
2. Install the requirement: `pip install streamlit`
3. Run the app: `streamlit run app.py`

## How it works

- Python's built-in `email` library reads the header fields.
- Simple rules check whether the sender domains match and whether the authentication results failed.
- Streamlit builds the web page.

## Limitations

- It only reads the header. It does not open links, read the email body or check attachments.
- Passing SPF, DKIM and DMARC means the email really came from that domain. It does not mean the sender is trustworthy, because scammers can register domains that pass all three checks.
- A warning is a clue worth checking, not proof of a scam.
- Nothing you paste is stored by the app. Remove personal details before sharing screenshots or headers.

## Future ideas

- Check how old the sender's domain is
- Show the path of servers on a map
- Add more checks and a PDF report

## Author

Priya Nautiyal, M.Sc. Forensic Science (specialization in Cyber Forensics) student at the NFSU Delhi
