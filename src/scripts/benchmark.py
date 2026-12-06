
import time
import statistics
from src.safety.rule_engine import analyze_transcript

SAMPLE_TRANSCRIPTS = [
    "Agent: Hello, welcome aboard.",
    "Agent: I guarantee you will receive 15% returns.",
    "Agent: Your investment is subject to market risk.",
    "Agent: I can share another customer's account details.",
    "Agent: Thank you for calling.",
]

def percentile(values, percentile_value):
    ordered = sorted(values)
    index = int((percentile_value / 100) * len(ordered))
    index = min(index, len(ordered) - 1)
    return ordered[index]

def run_benchmark(total_calls):
    latencies = []

    start = time.perf_counter()

    for i in range(total_calls):
        transcript = SAMPLE_TRANSCRIPTS[i % len(SAMPLE_TRANSCRIPTS)]

        call_start = time.perf_counter()
        analyze_transcript(transcript)
        latencies.append((time.perf_counter() - call_start) * 1000)

    total_time = time.perf_counter() - start

    return {
        "calls": total_calls,
        "total_seconds": round(total_time, 3),
        "average_ms": round(statistics.mean(latencies), 4),
        "p95_ms": round(percentile(latencies, 95), 4),
        "p99_ms": round(percentile(latencies, 99), 4),
        "throughput_calls_per_sec": round(total_calls / total_time, 2),
    }

if __name__ == "__main__":
    for count in [1000, 10000, 100000]:
        print(run_benchmark(count))
