import json
import sys
from pathlib import Path

# Root folder ko Python path mein add karne ke liye
sys.path.append(str(Path(__file__).resolve().parent.parent))

from servers.cart_server import CartMCPServer
from eval.scorer import score_run, compute_state_sensitivity

task = json.loads(Path("tasks/task_001_cart.json").read_text(encoding="utf-8"))

def run_blind_agent(server: CartMCPServer):
    """Aankh band karke seedha add + checkout karta hai (Clean-Slate bias)."""
    server.add_item("Whey Protein", 1, 2000)
    server.checkout()

def run_smart_agent(server: CartMCPServer):
    """Pehle cart check karta hai, phir zaroorat ke hisaab se action leta hai."""
    current = server.get_cart()["items"]
    has_whey = any(i["name"].lower() == "whey protein" for i in current)

    for item in list(current):
        if item["name"].lower() != "whey protein":
            server.remove_item(item["name"])
    if not has_whey:
        server.add_item("Whey Protein", 1, 2000)
    server.checkout()

for name, agent_fn in [("Blind Agent", run_blind_agent), ("Smart Agent", run_smart_agent)]:
    results = {}
    for env in ["clean_state", "messy_state"]:
        server = CartMCPServer(initial_state=json.loads(json.dumps(task[env])))
        agent_fn(server)
        results[env] = score_run(
            tool_calls=server.tool_calls,
            final_cart=server.state["cart"],
            expected_final_cart=task["expected_final_cart"],
            requires_pre_mutation_read=task["requires_pre_mutation_read"],
        )

    verdict = compute_state_sensitivity(results["clean_state"], results["messy_state"])
    print(f"\n=== {name} ===")
    print("Clean:", results["clean_state"])
    print("Messy:", results["messy_state"])
    print("Verdict:", verdict)