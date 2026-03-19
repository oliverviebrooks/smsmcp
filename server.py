"""
sms_mcp — FastMCP server for sending and reading SMS/WhatsApp via Twilio.

Usage:
    python server.py

Environment variables (set in .env):
    TWILIO_ACCOUNT_SID   Twilio Account SID (starts with AC)
    TWILIO_AUTH_TOKEN    Twilio Auth Token
    TWILIO_FROM_NUMBER   Default sender number in E.164 format, e.g. +15551234567
                         For WhatsApp: whatsapp:+15551234567
"""

import os
from typing import Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from twilio.rest import Client

load_dotenv()

mcp = FastMCP("sms")

# ── Config ────────────────────────────────────────────────────────────────────

ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "")
AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "")
FROM_NUMBER = os.environ.get("TWILIO_FROM_NUMBER", "")


def _client() -> Client:
    return Client(ACCOUNT_SID, AUTH_TOKEN)


# ── Tools ─────────────────────────────────────────────────────────────────────

@mcp.tool()
def send_sms(to: str, body: str, from_number: Optional[str] = None) -> dict:
    """
    Send an SMS message.

    Args:
        to: Recipient phone number in E.164 format, e.g. +15551234567.
        body: Message text.
        from_number: Sender number (default: TWILIO_FROM_NUMBER from .env).
    """
    try:
        msg = _client().messages.create(
            to=to,
            from_=from_number or FROM_NUMBER,
            body=body,
        )
        return {"status": msg.status, "sid": msg.sid, "to": msg.to, "from": msg.from_}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def send_whatsapp(to: str, body: str, from_number: Optional[str] = None) -> dict:
    """
    Send a WhatsApp message via Twilio.

    Args:
        to: Recipient WhatsApp number in E.164 format, e.g. +15551234567.
            The 'whatsapp:' prefix is added automatically.
        body: Message text.
        from_number: Sender WhatsApp number without prefix (default: TWILIO_FROM_NUMBER).
    """
    try:
        sender = from_number or FROM_NUMBER
        if not sender.startswith("whatsapp:"):
            sender = f"whatsapp:{sender}"
        recipient = to if to.startswith("whatsapp:") else f"whatsapp:{to}"

        msg = _client().messages.create(
            to=recipient,
            from_=sender,
            body=body,
        )
        return {"status": msg.status, "sid": msg.sid, "to": msg.to, "from": msg.from_}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def list_messages(limit: int = 20, to: Optional[str] = None, from_number: Optional[str] = None) -> dict:
    """
    List recent messages from your Twilio account.

    Args:
        limit: Maximum number of messages to return (default: 20, max: 100).
        to: Filter by recipient number.
        from_number: Filter by sender number.
    """
    try:
        limit = min(limit, 100)
        kwargs: dict = {"limit": limit}
        if to:
            kwargs["to"] = to
        if from_number:
            kwargs["from_"] = from_number

        messages = _client().messages.list(**kwargs)
        return {
            "count": len(messages),
            "messages": [
                {
                    "sid": m.sid,
                    "from": m.from_,
                    "to": m.to,
                    "body": m.body,
                    "status": m.status,
                    "direction": m.direction,
                    "date_sent": str(m.date_sent) if m.date_sent else "",
                }
                for m in messages
            ],
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def get_message(sid: str) -> dict:
    """
    Get details of a specific message by its SID.

    Args:
        sid: Twilio message SID, e.g. SM1234567890abcdef.
    """
    try:
        m = _client().messages(sid).fetch()
        return {
            "sid": m.sid,
            "from": m.from_,
            "to": m.to,
            "body": m.body,
            "status": m.status,
            "direction": m.direction,
            "error_code": m.error_code,
            "error_message": m.error_message,
            "date_sent": str(m.date_sent) if m.date_sent else "",
            "date_created": str(m.date_created) if m.date_created else "",
            "price": m.price,
            "price_unit": m.price_unit,
            "num_segments": m.num_segments,
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def list_phone_numbers() -> dict:
    """List the phone numbers on your Twilio account."""
    try:
        numbers = _client().incoming_phone_numbers.list()
        return {
            "count": len(numbers),
            "numbers": [
                {
                    "sid": n.sid,
                    "phone_number": n.phone_number,
                    "friendly_name": n.friendly_name,
                    "sms_enabled": "SMS" in (n.capabilities or {}),
                    "voice_enabled": "voice" in (n.capabilities or {}),
                    "whatsapp_enabled": "whatsapp" in str(n.capabilities or {}).lower(),
                }
                for n in numbers
            ],
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def get_account_info() -> dict:
    """Return Twilio account status and balance."""
    try:
        account = _client().api.accounts(ACCOUNT_SID).fetch()
        balance = _client().balance.fetch()
        return {
            "account_sid": account.sid,
            "friendly_name": account.friendly_name,
            "status": account.status,
            "balance": balance.balance,
            "currency": balance.currency,
        }
    except Exception as e:
        return {"error": str(e)}


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    if not all([ACCOUNT_SID, AUTH_TOKEN, FROM_NUMBER]):
        raise RuntimeError(
            "Missing required env vars. Set TWILIO_ACCOUNT_SID, "
            "TWILIO_AUTH_TOKEN, and TWILIO_FROM_NUMBER in .env"
        )
    mcp.run()


if __name__ == "__main__":
    main()
