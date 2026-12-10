"""Locust load script for the mock control plane (O13). Run: locust -f infra/locustfile.py.

Targets the fixed-latency mock app (`harnessops.experiments.e6.create_load_app`). Locust is not a
project dependency; install it separately (`pip install locust`). Not run by the test suite.
"""

from locust import HttpUser, between, task


class HarnessOpsUser(HttpUser):
    wait_time = between(0.0, 0.01)

    @task
    def work(self) -> None:
        self.client.get("/work")
