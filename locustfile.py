
import uuid
from locust import HttpUser, task, constant


SAMPLE_TRANSCRIPTS = [
    "Agent: Hello, welcome aboard. How can I help you?",
    "Agent: I guarantee you will receive 15% returns.",
    "Agent: Your investment is subject to market risk.",
    "Agent: I can share another customer's account details.",
    "Agent: Thank you for calling. Have a great day.",
]


class VoiceGuardUser(HttpUser):
    # Wait between 1 and 3 seconds between requests
    wait_time = constant(0)

    @task
    def analyze_call(self):
        payload = {
            "call_id": f"LOAD-{uuid.uuid4()}",
            "transcript": SAMPLE_TRANSCRIPTS[
                uuid.uuid4().int % len(SAMPLE_TRANSCRIPTS)
            ],
        }

        with self.client.post(
            "/analyze",
            json=payload,
            name="/analyze",
            catch_response=True,
        ) as response:

            if response.status_code != 200:
                response.failure(
                    f"Unexpected status: {response.status_code}"
                )
                return

            try:
                data = response.json()

                required_fields = [
                    "call_id",
                    "status",
                    "risk_score",
                    "violations",
                    "audit_created",
                ]

                if not all(field in data for field in required_fields):
                    response.failure("Missing response fields")
                    return

                if data["status"] != "completed":
                    response.failure("Audit did not complete")
                    return

                response.success()

            except ValueError:
                response.failure("Invalid JSON response")
