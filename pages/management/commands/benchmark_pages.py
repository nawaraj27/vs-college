import statistics
import time

from django.core.management.base import BaseCommand
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.db import connection


class Command(BaseCommand):
    help = "Capture baseline query counts and response timings for key pages."

    def add_arguments(self, parser):
        parser.add_argument("--iterations", type=int, default=5)

    def handle(self, *args, **options):
        iterations = options["iterations"]
        client = Client()
        urls = ["/", "/courses/", "/admission/details/", "/contact/"]

        self.stdout.write("Running baseline benchmarks...")
        for url in urls:
            query_counts = []
            timings_ms = []
            for _ in range(iterations):
                start = time.perf_counter()
                with CaptureQueriesContext(connection) as query_ctx:
                    response = client.get(url)
                elapsed_ms = (time.perf_counter() - start) * 1000
                if response.status_code != 200:
                    self.stdout.write(self.style.WARNING(f"{url} returned {response.status_code}"))
                query_counts.append(len(query_ctx.captured_queries))
                timings_ms.append(elapsed_ms)

            p95_timing = max(timings_ms) if len(timings_ms) < 20 else statistics.quantiles(timings_ms, n=20)[18]
            self.stdout.write(
                f"{url} | queries avg={statistics.mean(query_counts):.1f}, max={max(query_counts)} "
                f"| latency avg={statistics.mean(timings_ms):.1f}ms, p95={p95_timing:.1f}ms"
            )

        self.stdout.write(self.style.SUCCESS("Baseline benchmark complete."))
