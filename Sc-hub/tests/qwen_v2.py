"""Exercise the real local model with aggregate counts only. No pages or jobs."""
from catalogue import choose_plan
from agent_v2 import available, isolated

assert isolated() and not available()
winner = choose_plan([dict(unique=3, duplicates=0), dict(unique=1, duplicates=2)])
assert winner == 0, "Unexpected ranking"
print("Qwen v2 OK; isolation confirmed")
