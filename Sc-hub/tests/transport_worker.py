"""Worker process for the isolated transport Compose project only."""
import time
import agent_v2 as agent

assert agent.isolated()
agent.TOKEN = "isolated-tests-only"
deadline = time.monotonic() + 120
while time.monotonic() < deadline:
    if agent.available():
        try:
            job = agent.send("claim")
        except OSError:
            time.sleep(0.2)
            continue
        if job:
            agent.process(job)
    time.sleep(0.2)
raise TimeoutError("Controller did not complete")
