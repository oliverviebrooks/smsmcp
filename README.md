# sms_mcp

A FastMCP server for sending and reading SMS and WhatsApp messages via Twilio.

---

## Files

| File | Purpose |
|------|---------|
| `server.py` | FastMCP server with Twilio tools |
| `agent.py` | Interactive REPL for testing against Ollama |
| `requirements.txt` | Python dependencies |
| `.env.example` | Configuration template |

---

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Twilio credentials
python server.py
```

---

## Configuration (.env)

Get your credentials from the [Twilio Console](https://console.twilio.com).

| Variable | Description |
|----------|-------------|
| `TWILIO_ACCOUNT_SID` | Account SID — starts with `AC` |
| `TWILIO_AUTH_TOKEN` | Auth token |
| `TWILIO_FROM_NUMBER` | Default sender number in E.164 format, e.g. `+15551234567` |

```dotenv
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_FROM_NUMBER=+15551234567
```

For WhatsApp, use the same number — the `whatsapp:` prefix is added automatically by `send_whatsapp`.

---

## Tools

### `send_sms(to, body, from_number)`

Send an SMS.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `to` | `str` | required | Recipient in E.164 format, e.g. `+15559876543` |
| `body` | `str` | required | Message text |
| `from_number` | `str` | `TWILIO_FROM_NUMBER` | Override sender number |

Returns:

```json
{"status": "queued", "sid": "SMxxx", "to": "+15559876543", "from": "+15551234567"}
```

---

### `send_whatsapp(to, body, from_number)`

Send a WhatsApp message. The `whatsapp:` prefix is handled automatically.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `to` | `str` | required | Recipient number in E.164 format |
| `body` | `str` | required | Message text |
| `from_number` | `str` | `TWILIO_FROM_NUMBER` | Override sender number |

Your Twilio number must be enrolled in the [WhatsApp sandbox](https://console.twilio.com/us1/develop/sms/try-it-out/whatsapp-learn) or approved for WhatsApp Business.

---

### `list_messages(limit, to, from_number)`

List recent messages from your Twilio account log.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | `int` | `20` | Maximum messages (max 100) |
| `to` | `str` | *(none)* | Filter by recipient number |
| `from_number` | `str` | *(none)* | Filter by sender number |

Each message includes `sid`, `from`, `to`, `body`, `status`, `direction`, and `date_sent`. Direction is `inbound` or `outbound-api`.

---

### `get_message(sid)`

Get full details of a specific message including price and error info.

| Parameter | Type | Description |
|-----------|------|-------------|
| `sid` | `str` | Twilio message SID, e.g. `SMxxx` |

Returns all fields including `error_code`, `error_message`, `price`, `price_unit`, and `num_segments`.

---

### `list_phone_numbers()`

List the phone numbers on your Twilio account with their capabilities.

Returns:

```json
{
  "count": 1,
  "numbers": [
    {
      "sid": "PNxxx",
      "phone_number": "+15551234567",
      "friendly_name": "My Number",
      "sms_enabled": true,
      "voice_enabled": true,
      "whatsapp_enabled": false
    }
  ]
}
```

---

### `get_account_info()`

Return account status and current balance.

```json
{
  "account_sid": "ACxxx",
  "friendly_name": "My Project",
  "status": "active",
  "balance": "12.34",
  "currency": "USD"
}
```

---

## agent.py

Interactive REPL that connects to `server.py` as a subprocess (JSON-RPC over
stdio) and drives an Ollama model with its tools. The agent system prompt
instructs the model to confirm recipient and content before sending.

### Usage

```
python agent.py [--model <model>] [--url <url>]
```

| Argument | Default | Description |
|----------|---------|-------------|
| `--model` | `qwen2.5:latest` | Ollama model name |
| `--url` | `http://localhost:11434/v1` | Ollama API base URL |

### Example session

```
SMS Agent ready (model: qwen2.5:latest). Type 'quit' to exit.

Tools: ['send_sms', 'send_whatsapp', 'list_messages', 'get_message', 'list_phone_numbers', 'get_account_info']

You: text +15559876543 and tell them the meeting is at 3pm
  [tool] send_sms({"to": "+15559876543", "body": "Hey, just a reminder that the meeting is at 3pm."})
  [result] {"status": "queued", "sid": "SMxxx", ...}
```

Type `quit` or `exit` to close the session.
