import os
import smtplib
from email.message import EmailMessage
import time

import psycopg
from flask import Flask, redirect, render_template_string, request, url_for
from opentelemetry._logs import SeverityNumber
from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import SimpleLogRecordProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk._logs import LogRecord

app = Flask(__name__)

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://demo:demo@localhost:5432/demo"
)
MAIL_HOST = os.getenv("MAIL_HOST", "localhost:1025")
OTLP_LOGS_ENDPOINT = os.getenv(
    "OTEL_EXPORTER_OTLP_LOGS_ENDPOINT", "http://localhost:4318/v1/logs"
)

log_provider = LoggerProvider(
    resource=Resource.create({"service.name": "docker-demo-web"})
)
log_provider.add_log_record_processor(
    SimpleLogRecordProcessor(OTLPLogExporter(endpoint=OTLP_LOGS_ENDPOINT))
)
telemetry_logger = log_provider.get_logger("docker-demo")


def connect_to_database():
    return psycopg.connect(DATABASE_URL)


def save_message(name: str, message: str) -> int:
    with connect_to_database() as connection:
        row = connection.execute(
            "INSERT INTO messages (name, message) VALUES (%s, %s) RETURNING id",
            (name, message),
        ).fetchone()
        return row[0]


def get_messages():
    with connect_to_database() as connection:
        return connection.execute(
            "SELECT name, message, created_at FROM messages ORDER BY id DESC LIMIT 10"
        ).fetchall()


def send_notification(name: str, message: str):
    host, port = MAIL_HOST.rsplit(":", 1)
    email = EmailMessage()
    email["Subject"] = "A new message from the Docker demo"
    email["From"] = "demo@example.test"
    email["To"] = "inbox@example.test"
    email.set_content(f"{name} sent a message:\n\n{message}")
    with smtplib.SMTP(host, int(port), timeout=3) as smtp:
        smtp.send_message(email)


PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Docker demo message board</title>
  <style>
    body { font: 16px system-ui, sans-serif; max-width: 720px; margin: 3rem auto; padding: 0 1rem; color: #172033; }
    input, textarea, button { box-sizing: border-box; width: 100%; padding: .7rem; margin: .35rem 0 1rem; font: inherit; }
    textarea { min-height: 7rem; }
    button { background: #1264a3; color: white; border: 0; cursor: pointer; }
    article { border-top: 1px solid #ccd3dc; padding: 1rem 0; }
    small { color: #526174; }
  </style>
</head>
<body>
  <h1>Docker demo message board</h1>
  <p>Messages are stored in PostgreSQL, emailed to Mailpit, and logged through OpenTelemetry.</p>
  {% if notice %}<p role="status">{{ notice }}</p>{% endif %}
  <form method="post" action="{{ url_for('submit') }}">
    <label>Name <input name="name" required maxlength="80"></label>
    <label>Message <textarea name="message" required maxlength="2000"></textarea></label>
    <button type="submit">Send message</button>
  </form>
  <h2>Recent messages</h2>
  {% for name, message, created_at in messages %}
    <article><strong>{{ name }}</strong><p>{{ message }}</p><small>{{ created_at }}</small></article>
  {% else %}
    <p>No messages yet.</p>
  {% endfor %}
</body>
</html>
"""


@app.get("/")
def home():
    messages = get_messages()
    return render_template_string(PAGE, messages=messages, notice=request.args.get("notice"))


@app.post("/messages")
def submit():
    name = request.form["name"].strip()
    message = request.form["message"].strip()
    if not name or not message:
        return redirect(url_for("home", notice="Please enter both a name and a message."))

    message_id = save_message(name, message)
    email_sent = True
    try:
        send_notification(name, message)
    except (OSError, smtplib.SMTPException) as error:
        email_sent = False
        app.logger.warning("Mail notification failed: %s", error)

    telemetry_logger.emit(
        LogRecord(
            resource=log_provider.resource,
            timestamp=time.time_ns(),
            observed_timestamp=time.time_ns(),
            severity_text="INFO",
            severity_number=SeverityNumber.INFO,
            body="Message submitted",
            attributes={
                "message.id": message_id,
                "mail.sent": email_sent
            }
        )
    )
    notice = "Message saved and email sent to Mailpit." if email_sent else "Message saved; Mailpit could not be reached."
    return redirect(url_for("home", notice=notice))


@app.get("/health")
def health():
    with connect_to_database() as connection:
        connection.execute("SELECT 1")
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
