
import uuid
from locust import HttpUser, task, constant
from locustfile import SAMPLE_TRANSCRIPTS


class VoiceGuardStressUser(HttpUser):
    wait_time = constant(0)

    @task
    def analyze_call(self):
        payload = {
            "call_id": f"STRESS-{uuid.uuid4()}",
            "transcript": SAMPLE_TRANSCRIPTS[
                uuid.uuid4().int % len(SAMPLE_TRANSCRIPTS)
            ],
        }

        self.client.post(
            "/analyze",
            json=payload,
            name="/analyze",
        )
