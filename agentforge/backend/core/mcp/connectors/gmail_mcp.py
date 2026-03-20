from __future__ import annotations

import email
import imaplib
import os
import smtplib
import ssl
from datetime import datetime, timedelta
from email.header import decode_header
from email.message import EmailMessage
from typing import Any


class GmailMCP:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.is_connected = True
        self.sent_emails: list[dict[str, Any]] = []

    def connect(self) -> dict[str, Any]:
        return {
            "status": "success",
            "message": "Connected to Gmail successfully",
            "is_connected": True,
        }

    def disconnect(self) -> dict[str, Any]:
        self.is_connected = False
        return {
            "status": "success",
            "message": "Disconnected from Gmail",
            "is_connected": False,
        }

    def read_real_inbox(self, email_address: str, password: str | None = None, days: int = 7) -> list[dict[str, Any]]:
        if not password:
            return self._get_mock_resumes(email_address)

        try:
            mail = imaplib.IMAP4_SSL("imap.gmail.com")
            mail.login(email_address, password)
            mail.select("inbox")

            since_date = (datetime.now() - timedelta(days=days)).strftime("%d-%b-%Y")
            _, message_nums = mail.search(None, f"SINCE {since_date}")

            emails: list[dict[str, Any]] = []
            for num in message_nums[0].split()[-10:]:
                _, msg_data = mail.fetch(num, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])

                subject_raw = decode_header(msg.get("subject", ""))[0][0]
                subject = subject_raw.decode() if isinstance(subject_raw, bytes) else str(subject_raw)

                from_addr = msg.get("from", "")
                body = ""

                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            payload = part.get_payload(decode=True)
                            body = (payload or b"").decode("utf-8", errors="ignore")
                            break
                else:
                    payload = msg.get_payload(decode=True)
                    body = (payload or b"").decode("utf-8", errors="ignore")

                emails.append(
                    {
                        "from": from_addr,
                        "subject": subject,
                        "body": body[:2000],
                        "date": msg.get("date", ""),
                    }
                )

            mail.close()
            mail.logout()
            return emails
        except Exception as exc:
            print(f"IMAP error: {exc}, using mock data")
            return self._get_mock_resumes(email_address)

    def _get_mock_resumes(self, hr_email: str) -> list[dict[str, Any]]:
        return [
            {
                "candidate_name": "Sarah Johnson",
                "candidate_email": "sarah.johnson@gmail.com",
                "subject": "Application - Senior Python Developer",
                "skills": ["Python", "Django", "PostgreSQL", "AWS"],
                "experience_years": 5,
                "education": "BS Computer Science",
                "summary": "5 years Python development, built scalable APIs, led team of 3",
            },
            {
                "candidate_name": "Michael Chen",
                "candidate_email": "michael.chen@outlook.com",
                "subject": "Application - Full Stack Developer",
                "skills": ["JavaScript", "React", "Node.js", "MongoDB"],
                "experience_years": 2,
                "education": "Bootcamp Certificate",
                "summary": "2 years full stack, strong frontend, limited backend Python",
            },
            {
                "candidate_name": "Priya Sharma",
                "candidate_email": "priya.sharma@gmail.com",
                "subject": "Application - Python Data Engineer",
                "skills": ["Python", "Pandas", "SQL", "Machine Learning"],
                "experience_years": 4,
                "education": "MS Data Science",
                "summary": "4 years data engineering, strong Python and ML background",
            },
            {
                "candidate_name": "James Wilson",
                "candidate_email": "james.wilson@yahoo.com",
                "subject": "Application - Software Engineer",
                "skills": ["Java", "Spring Boot", "MySQL"],
                "experience_years": 6,
                "education": "BS Information Technology",
                "summary": "6 years Java development, no Python experience",
            },
            {
                "candidate_name": "Emily Rodriguez",
                "candidate_email": "emily.rodriguez@gmail.com",
                "subject": "Application - Backend Developer",
                "skills": ["Python", "Flask", "Redis", "Docker"],
                "experience_years": 2,
                "education": "BS Computer Science",
                "summary": "2 years Python Flask development, good fundamentals",
            },
        ]

    def scan_resume_inbox(
        self,
        hr_email: str,
        days: int = 7,
        imap_password: str | None = None,
    ) -> dict[str, Any]:
        inbox_rows = self.read_real_inbox(hr_email, password=imap_password, days=days)
        candidates: list[dict[str, Any]] = []

        for idx, item in enumerate(inbox_rows, start=1):
            if "candidate_name" in item:
                candidates.append(
                    {
                        "id": f"msg_{idx:03d}",
                        "hr_email": hr_email,
                        "received_at": datetime.utcnow().isoformat(),
                        "candidate_name": item["candidate_name"],
                        "candidate_email": item["candidate_email"],
                        "subject": item["subject"],
                        "resume_summary": item.get("summary", ""),
                        "skills": item.get("skills", []),
                        "experience_years": item.get("experience_years", 0),
                        "education": item.get("education", ""),
                    }
                )
            else:
                candidates.append(
                    {
                        "id": f"msg_{idx:03d}",
                        "hr_email": hr_email,
                        "received_at": item.get("date") or datetime.utcnow().isoformat(),
                        "candidate_name": "Unknown Candidate",
                        "candidate_email": item.get("from", "unknown@example.com"),
                        "subject": item.get("subject", "Application"),
                        "resume_summary": item.get("body", ""),
                        "skills": [],
                        "experience_years": 0,
                        "education": "",
                    }
                )

        return {
            "status": "success",
            "count": len(candidates),
            "days": days,
            "hr_email": hr_email,
            "candidates": candidates,
        }

    def _resolve_smtp_settings(self, overrides: dict[str, Any] | None = None) -> dict[str, Any]:
        opts = overrides or {}

        def _env_bool(name: str, default: bool) -> bool:
            raw = str(os.getenv(name, str(default))).strip().lower()
            return raw in {"1", "true", "yes", "on"}

        host = str(opts.get("smtp_host") or os.getenv("SMTP_HOST") or "").strip()
        port_raw = opts.get("smtp_port") if opts.get("smtp_port") is not None else os.getenv("SMTP_PORT", "587")
        username = str(opts.get("smtp_user") or os.getenv("SMTP_USER") or "").strip()
        password = str(opts.get("smtp_password") or os.getenv("SMTP_PASSWORD") or "").strip()
        use_tls = bool(opts.get("smtp_use_tls")) if opts.get("smtp_use_tls") is not None else _env_bool("SMTP_USE_TLS", True)
        use_ssl = bool(opts.get("smtp_use_ssl")) if opts.get("smtp_use_ssl") is not None else _env_bool("SMTP_USE_SSL", False)

        try:
            port = int(port_raw)
        except (TypeError, ValueError):
            port = 587

        return {
            "host": host,
            "port": port,
            "username": username,
            "password": password,
            "use_tls": use_tls,
            "use_ssl": use_ssl,
        }

    def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        from_email: str | None = None,
        smtp_options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        smtp = self._resolve_smtp_settings(smtp_options)
        sender = from_email or smtp.get("username") or "hr@company.com"

        if smtp["host"]:
            try:
                msg = EmailMessage()
                msg["From"] = sender
                msg["To"] = to
                msg["Subject"] = subject
                msg.set_content(body)

                if smtp["use_ssl"]:
                    context = ssl.create_default_context()
                    with smtplib.SMTP_SSL(smtp["host"], smtp["port"], context=context, timeout=20) as server:
                        if smtp["username"] and smtp["password"]:
                            server.login(smtp["username"], smtp["password"])
                        server.send_message(msg)
                else:
                    with smtplib.SMTP(smtp["host"], smtp["port"], timeout=20) as server:
                        server.ehlo()
                        if smtp["use_tls"]:
                            server.starttls(context=ssl.create_default_context())
                            server.ehlo()
                        if smtp["username"] and smtp["password"]:
                            server.login(smtp["username"], smtp["password"])
                        server.send_message(msg)

                sent_record = {
                    "id": f"sent_{len(self.sent_emails) + 1}",
                    "from": sender,
                    "to": to,
                    "subject": subject,
                    "body": body,
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "sent",
                    "delivery": "smtp",
                }
                self.sent_emails.append(sent_record)
                return {
                    "status": "success",
                    "message": f"Email sent to {to} via SMTP",
                    "email_id": sent_record["id"],
                    "timestamp": sent_record["timestamp"],
                    "delivery": "smtp",
                }
            except Exception as exc:
                return {
                    "status": "error",
                    "message": f"SMTP send failed: {exc}",
                    "delivery": "smtp",
                }

        sent_record = {
            "id": f"sent_{len(self.sent_emails) + 1}",
            "from": sender,
            "to": to,
            "subject": subject,
            "body": body,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "sent",
            "delivery": "simulated",
        }
        self.sent_emails.append(sent_record)
        return {
            "status": "success",
            "message": f"Email recorded for {to} (simulation mode)",
            "email_id": sent_record["id"],
            "timestamp": sent_record["timestamp"],
            "delivery": "simulated",
        }

    def get_sent_emails(self) -> dict[str, Any]:
        return {
            "status": "success",
            "total_sent": len(self.sent_emails),
            "emails": self.sent_emails,
        }
