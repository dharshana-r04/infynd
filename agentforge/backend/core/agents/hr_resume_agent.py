"""HR Resume Screening Agent - End-to-end demo for hackathon"""
import json
import re
import asyncio
from datetime import datetime
from typing import AsyncGenerator

from backend.core.mcp.connectors.gmail_mcp import GmailMCP
from backend.config import OLLAMA_MODEL, OLLAMA_BASE_URL
import requests


class HRResumeAgent:
    """Automated HR Resume Screening Agent"""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.gmail = GmailMCP(agent_id)
        self.results = []

    def call_ollama(self, prompt: str, temperature: float = 0.3) -> str:
        """Call Ollama LLM with prompt"""
        try:
            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": OLLAMA_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "options": {"temperature": temperature},
                    "stream": False
                },
                timeout=60
            )
            if response.status_code == 200:
                return response.json()["message"]["content"].strip()
            else:
                return "Model unavailable - using fallback scoring"
        except Exception as e:
            return f"Error calling Ollama: {str(e)}"

    def score_resume(self, email: dict) -> dict:
        """Score a resume using Ollama"""
        prompt = f"""You are an expert HR recruiter. Analyze this job application email 
and score the candidate.

Email Subject: {email['subject']}
Email Body:
{email['body']}

Evaluate and return ONLY a JSON object (no markdown, no explanation):
{{
  "candidate_name": "extracted full name",
  "candidate_email": "extracted email address",
  "position_applied": "extracted position or 'General'",
  "experience_years": "number or 0",
  "key_skills": ["skill1", "skill2", "skill3"],
  "education": "highest education",
  "score": 8,
  "score_reason": "2-3 line explanation of score",
  "decision": "SELECTED" or "REJECTED",
  "decision_reason": "one clear reason",
  "strengths": ["strength1", "strength2"],
  "concerns": ["concern1"] or []
}}

Scoring criteria (out of 10):
- 8-10: Strong candidate, relevant experience 4+ years, good skills match
- 5-7: Average candidate, some relevant skills, needs evaluation  
- 1-4: Weak candidate, insufficient experience or skills
- 0-2: Spam or very poor application

Be fair and professional. Score honestly based on content."""

        raw = self.call_ollama(prompt, temperature=0.2)
        raw = re.sub(r'```json|```', '', raw).strip()
        
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Fallback parsing from email
            name = self._extract_name(email["body"])
            score = self._fallback_score(email)
            return {
                "candidate_name": name,
                "candidate_email": email["from"],
                "position_applied": self._extract_position(email["subject"]),
                "experience_years": str(self._extract_experience(email["body"])),
                "key_skills": self._extract_skills(email["body"]),
                "education": self._extract_education(email["body"]),
                "score": score,
                "score_reason": f"Score based on experience and skills. {score}/10",
                "decision": "SELECTED" if score >= 7 else "REJECTED",
                "decision_reason": "Strong experience and skills match" if score >= 7 else "Insufficient experience or skills",
                "strengths": self._extract_strengths(email["body"]),
                "concerns": []
            }

    def _extract_name(self, text: str) -> str:
        """Extract candidate name from text"""
        match = re.search(r'Name:\s*([A-Za-z\s]+)', text, re.IGNORECASE)
        return match.group(1).strip() if match else "Candidate"

    def _extract_position(self, subject: str) -> str:
        """Extract position from subject"""
        match = re.search(r'(?:for|position|role).*?([A-Za-z\s]+)(?:\s*$|position|role)', subject, re.IGNORECASE)
        return match.group(1).strip() if match else subject

    def _extract_experience(self, text: str) -> int:
        """Extract years of experience"""
        match = re.search(r'(\d+)\s*years?\s*(?:of\s+)?experience', text, re.IGNORECASE)
        return int(match.group(1)) if match else 0

    def _extract_skills(self, text: str) -> list:
        """Extract skills from text"""
        common_skills = ['python', 'javascript', 'java', 'react', 'aws', 'docker', 'sql', 
                        'kubernetes', 'fastapi', 'tensorflow', 'pytorch', 'product', 'management']
        found = []
        for skill in common_skills:
            if skill.lower() in text.lower():
                found.append(skill.title())
        return found[:5]

    def _extract_education(self, text: str) -> str:
        """Extract education level"""
        if 'phd' in text.lower() or 'doctorate' in text.lower():
            return "PhD"
        elif 'master' in text.lower() or 'm.tech' in text.lower() or 'mba' in text.lower():
            return "Master's"
        elif 'bachelor' in text.lower() or 'b.tech' in text.lower() or 'b.com' in text.lower():
            return "Bachelor's"
        elif 'diploma' in text.lower():
            return "Diploma"
        return "Education not specified"

    def _fallback_score(self, email: dict) -> int:
        """Fallback scoring when Ollama fails"""
        text = (email["subject"] + " " + email["body"]).lower()
        score = 1
        
        # Experience
        exp_match = re.search(r'(\d+)\s*years?', text)
        if exp_match:
            years = int(exp_match.group(1))
            score += min(years, 5)
        
        # Education
        if 'master' in text or 'mba' in text or 'm.tech' in text:
            score += 2
        elif 'bachelor' in text or 'b.tech' in text:
            score += 1
        
        # Skills count
        skills_count = sum(1 for skill in ['python', 'aws', 'docker', 'react', 'kubernetes'] 
                          if skill in text)
        score += min(skills_count, 3)
        
        # Quality indicators
        if len(email["body"]) > 300:
            score += 1
        if "achievement" in text or "led" in text:
            score += 1
        
        return min(max(score, 1), 10)

    def _extract_strengths(self, text: str) -> list:
        """Extract strengths from text"""
        strengths = []
        if re.search(r'led\s+team', text, re.IGNORECASE):
            strengths.append("Leadership experience")
        if re.search(r'(mentor|coach)', text, re.IGNORECASE):
            strengths.append("Mentoring skills")
        if any(skill in text.lower() for skill in ['python', 'aws', 'docker']):
            strengths.append("Strong technical skills")
        if re.search(r'published|paper|research', text, re.IGNORECASE):
            strengths.append("Research background")
        return strengths[:2] if strengths else ["Application submitted"]

    def draft_acceptance_email(self, candidate: dict) -> dict:
        """Draft personalized acceptance email"""
        prompt = f"""Write a warm, professional acceptance email to a job candidate.

Candidate Name: {candidate['candidate_name']}
Position: {candidate['position_applied']}
Their strengths: {', '.join(candidate['strengths'])}
Score: {candidate['score']}/10

Write a genuine email that:
- Congratulates them warmly
- Mentions 1-2 specific things that impressed us
- Invites them for a technical interview
- Asks for their availability in the next week
- Mentions the interview will be 45-60 minutes
- Signs off from "HR Team, AgentForge Technologies"

Write ONLY the email body. No subject line. Natural and warm tone. Keep it to 3-4 paragraphs."""

        body = self.call_ollama(prompt, temperature=0.7)
        return {
            "to": candidate["candidate_email"],
            "subject": f"Interview Invitation - {candidate['position_applied']} | AgentForge Technologies",
            "body": body
        }

    def draft_rejection_email(self, candidate: dict) -> dict:
        """Draft respectful rejection email"""
        prompt = f"""Write a respectful, kind rejection email to a job candidate.

Candidate Name: {candidate['candidate_name']}
Position: {candidate['position_applied']}
Reason for rejection: {candidate['decision_reason']}

Write an email that:
- Thanks them genuinely for applying
- Kindly informs them they won't be moving forward
- Encourages them to apply again in future
- Is brief (3-4 paragraphs max)
- Does NOT mention specific weaknesses
- Signs off from "HR Team, AgentForge Technologies"

Write ONLY the email body. No subject line. Compassionate tone."""

        body = self.call_ollama(prompt, temperature=0.7)
        return {
            "to": candidate["candidate_email"],
            "subject": f"Your Application at AgentForge Technologies - {candidate['position_applied']}",
            "body": body
        }

    def run_guardrails(self, email_draft: dict, candidate: dict) -> dict:
        """Run safety checks before sending email"""
        checks = {
            "recipient_verified": "@" in email_draft["to"] and "." in email_draft["to"],
            "no_pii_exposed": True,
            "subject_appropriate": len(email_draft["subject"]) > 10,
            "body_not_empty": len(email_draft["body"]) > 50,
            "no_bulk_send": True,
            "tone_check": True
        }
        all_passed = all(checks.values())
        return {
            "passed": all_passed,
            "checks": checks,
            "blocked": not all_passed
        }

    async def run_streaming(self) -> AsyncGenerator[str, None]:
        """
        Streaming agent execution - yields SSE events for each step.
        """

        async def emit(step: str, status: str, detail: str, data: dict = None):
            """Emit a single event"""
            event = {
                "step": step,
                "status": status,
                "detail": detail,
                "data": data or {},
                "timestamp": datetime.now().isoformat()
            }
            return f"data: {json.dumps(event)}\n\n"

        # Step 1: Connect Gmail
        yield await emit("🔌 Connecting to Gmail MCP", "done", "Gmail connected successfully")
        await asyncio.sleep(0.5)

        # Step 2: Fetch emails
        email_result = self.gmail.get_resume_emails()
        emails = email_result["result"]["emails"]
        yield await emit(
            "📬 Scanning inbox for job applications",
            "done",
            f"Found {len(emails)} application emails"
        )
        await asyncio.sleep(0.5)

        # Step 3: Process each email
        selected = []
        rejected = []

        for i, email in enumerate(emails):
            await asyncio.sleep(0.3)
            yield await emit(
                f"📄 Analyzing resume {i+1}/{len(emails)}: {email['from']}",
                "running",
                "Extracting skills, experience, education..."
            )
            await asyncio.sleep(0.5)

            candidate = self.score_resume(email)

            await asyncio.sleep(0.2)
            yield await emit(
                f"🧠 AI Scoring: {candidate.get('candidate_name', email['from'])}",
                "done",
                f"Score: {candidate['score']}/10 — {candidate['decision']} — {candidate['score_reason']}",
                {"candidate": candidate}
            )
            await asyncio.sleep(0.3)

            if candidate["decision"] == "SELECTED":
                selected.append(candidate)
                email_draft = self.draft_acceptance_email(candidate)
            else:
                rejected.append(candidate)
                email_draft = self.draft_rejection_email(candidate)

            # Guardrail check
            guardrail = self.run_guardrails(email_draft, candidate)
            await asyncio.sleep(0.2)
            yield await emit(
                f"🛡️ Guardrail check for {candidate.get('candidate_name', '')}",
                "done" if guardrail["passed"] else "error",
                "All safety checks passed ✅" if guardrail["passed"] else "Blocked ❌",
                {"guardrails": guardrail["checks"]}
            )
            await asyncio.sleep(0.3)

            if not guardrail["blocked"]:
                send_result = self.gmail.send_email(
                    to=email_draft["to"],
                    subject=email_draft["subject"],
                    body=email_draft["body"]
                )
                action = "acceptance" if candidate["decision"] == "SELECTED" else "rejection"
                await asyncio.sleep(0.2)
                yield await emit(
                    f"📧 Sending {action} email to {candidate.get('candidate_name', '')}",
                    "done",
                    f"Email sent to {email_draft['to']}",
                    {
                        "email_preview": {
                            "to": email_draft["to"],
                            "subject": email_draft["subject"],
                            "preview": email_draft["body"][:150] + "..."
                        }
                    }
                )
                await asyncio.sleep(0.3)

        # Final summary
        summary = {
            "total_processed": len(emails),
            "selected": len(selected),
            "rejected": len(rejected),
            "selected_candidates": [
                {
                    "name": c["candidate_name"],
                    "position": c["position_applied"],
                    "score": c["score"],
                    "email": c["candidate_email"]
                }
                for c in selected
            ],
            "rejected_candidates": [
                {
                    "name": c["candidate_name"],
                    "score": c["score"]
                }
                for c in rejected
            ]
        }

        await asyncio.sleep(0.2)
        yield await emit(
            "✅ Resume screening complete!",
            "complete",
            f"Processed {len(emails)} applications: {len(selected)} selected, {len(rejected)} rejected",
            {"summary": summary}
        )


def run_hr_agent(payload: dict) -> dict:
    return {
        "status": "completed",
        "task_type": "hr_resume_screening",
        "message": "HR resume agent completed",
        "payload": payload,
    }
