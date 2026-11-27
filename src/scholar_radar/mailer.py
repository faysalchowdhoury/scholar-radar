"""Daily email dispatcher (stdlib smtplib + email.mime).

Credentials come only from the environment (GitHub Secrets): GMAIL_USER, GMAIL_APP_PASSWORD and
optional RECIPIENT_EMAIL (defaults to GMAIL_USER). Missing secrets -> clear warning, no failure.
"""

from __future__ import annotations

import html
import logging
import os
import re
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formatdate, make_msgid
from pathlib import Path

log = logging.getLogger(__name__)

SMTP_HOST = "smtp.gmail.com"


def _inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return s


def _cells(row: str) -> list[str]:
    row = row.strip().strip("|")
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]


def markdown_to_html(md: str) -> str:
    """Minimal Markdown renderer for the brief: headings, lists, tables, quotes, fenced <pre> blocks."""
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            out.append('<pre style="background:#f4f6f8;padding:10px;border-radius:6px;white-space:pre;'
                       'overflow-x:auto;font-family:Menlo,Consolas,monospace;font-size:12px">'
                       + html.escape("\n".join(block), quote=False) + "</pre>")
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>")
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            head = "".join(f'<th style="border:1px solid #ccc;padding:4px">{_inline(c)}</th>' for c in _cells(rows[0]))
            body = "".join("<tr>" + "".join(f'<td style="border:1px solid #ccc;padding:4px;vertical-align:top">{_inline(c)}</td>'
                                            for c in _cells(r)) + "</tr>" for r in rows[2:])
            out.append(f'<table style="border-collapse:collapse;font-size:13px"><tr>{head}</tr>{body}</table>')
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s", line):
            ordered = bool(re.match(r"^\s*\d+\.", line))
            items = []
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s", lines[i]):
                items.append(re.sub(r"^\s*([-*]|\d+\.)\s", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if line.startswith(">"):
            out.append(f'<blockquote style="color:#555;border-left:3px solid #ccc;margin:0;padding-left:10px">{_inline(line[1:].strip())}</blockquote>')
        elif line.strip() == "---":
            out.append("<hr>")
        elif line.strip():
            out.append(f"<p>{_inline(line)}</p>")
        i += 1
    return ('<html><body style="font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;max-width:900px;'
            'line-height:1.5;color:#1d1d1f">' + "\n".join(out) + "</body></html>")


def build_message(md: str, sender: str, recipient: str, subject: str) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="scholar-radar.local")
    msg.attach(MIMEText(md, "plain", "utf-8"))
    msg.attach(MIMEText(markdown_to_html(md), "html", "utf-8"))
    return msg


def email_config() -> dict | None:
    user = os.environ.get("GMAIL_USER", "").strip()
    pwd = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    if not user or not pwd:
        return None
    return {"user": user, "password": pwd.replace(" ", ""),
            "recipient": os.environ.get("RECIPIENT_EMAIL", "").strip() or user}


def send_brief(brief_path: Path, subject: str | None = None, smtp_ssl_cls=smtplib.SMTP_SSL,
               smtp_cls=smtplib.SMTP) -> bool:
    """Send the brief. Returns True if sent, False if skipped (no secrets). Raises only if both transports fail."""
    cfg = email_config()
    if cfg is None:
        log.warning("Email skipped: GMAIL_USER / GMAIL_APP_PASSWORD secrets are not configured. "
                    "Add them under Settings → Secrets and variables → Actions to receive the daily digest.")
        return False
    md = Path(brief_path).read_text(encoding="utf-8")
    first = md.splitlines()[0].lstrip("# ").strip() if md else "Scholar Radar Daily Brief"
    msg = build_message(md, cfg["user"], cfg["recipient"], subject or first)
    recipients = [r.strip() for r in cfg["recipient"].split(",") if r.strip()]
    ctx = ssl.create_default_context()
    try:
        with smtp_ssl_cls(SMTP_HOST, 465, context=ctx, timeout=30) as s:
            s.login(cfg["user"], cfg["password"])
            s.sendmail(cfg["user"], recipients, msg.as_string())
        log.info("Brief emailed via %s:465 (SSL) to %d recipient(s)", SMTP_HOST, len(recipients))
        return True
    except (smtplib.SMTPException, OSError) as exc:
        log.warning("SMTP SSL on 465 failed (%s); falling back to 587 STARTTLS", exc)
    with smtp_cls(SMTP_HOST, 587, timeout=30) as s:
        s.ehlo()
        s.starttls(context=ctx)
        s.ehlo()
        s.login(cfg["user"], cfg["password"])
        s.sendmail(cfg["user"], recipients, msg.as_string())
    log.info("Brief emailed via %s:587 (STARTTLS) to %d recipient(s)", SMTP_HOST, len(recipients))
    return True
