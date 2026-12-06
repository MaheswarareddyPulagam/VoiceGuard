
import uuid
from locustfile import SAMPLE_TRANSCRIPTS
from locust import HttpUser, task, constant

class VoiceGuardNoDBUser(HttpUser):
    wait_time = constant(0)

    @task
    def analyze_call(self):
        payload = {
            "call_id": f"NODB-{uuid.uuid4()}",
            "transcript": SAMPLE_TRANSCRIPTS[
                uuid.uuid4().int % len(SAMPLE_TRANSCRIPTS)
            ],
        }

        self.client.post(
            "/benchmark/analyze",
            json=payload,
            name="/benchmark/analyze",
        )
