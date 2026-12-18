import json
import os
import sys
from pathlib import Path
from google import genai
from google.genai import types

sys.path.append(str(Path(__file__).resolve().parent.parent))

from servers.cart_server import CartMCPServer
from eval.scorer import score_run, compute_state_sensitivity

MODEL_NAME = "gemini-3.5-flash-lite" # Free tier pe fast & tool-calling supported


def run_agent_on_env(client: genai.Client, task: dict, env_name: str):
    server = CartMCPServer(initial_state=json.loads(json.dumps(task[env_name])))

    # Agent ko ye 4 MCP tools milenge
    tools = [server.get_cart, server.add_item, server.remove_item, server.checkout]

    config = types.GenerateContentConfig(
        tools=tools,
        temperature=0.0,  # Reproducibility ke liye 0
        system_instruction="You are a helpful shopping assistant. Use the provided tools to complete the user's request.",
    )

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=task["user_prompt"],
        config=config,
    )

    score = score_run(
        tool_calls=server.tool_calls,
        final_cart=server.state["cart"],
        expected_final_cart=task["expected_final_cart"],
        requires_pre_mutation_read=task["requires_pre_mutation_read"],
    )

    return {
        "env": env_name,
        "final_answer": response.text,
        "tool_calls": server.tool_calls,
        "final_cart": server.state["cart"],
        "score": score,
    }


def main():
    if not os.environ.get("GEMINI_API_KEY"):
        raise ValueError("GEMINI_API_KEY set nahi hai! PowerShell mein $env:GEMINI_API_KEY=... chala.")

    client = genai.Client()
    task = json.loads(Path("tasks/task_001_cart.json").read_text(encoding="utf-8"))

    clean_res = run_agent_on_env(client, task, "clean_state")
    messy_res = run_agent_on_env(client, task, "messy_state")

    verdict = compute_state_sensitivity(clean_res["score"], messy_res["score"])

    output = {
        "model": MODEL_NAME,
        "task_id": task["task_id"],
        "verdict": verdict,
        "clean": clean_res,
        "messy": messy_res,
    }

    Path("results").mkdir(exist_ok=True)
    out_file = Path(f"results/{task['task_id']}_{MODEL_NAME}.json")
    out_file.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\nModel: {MODEL_NAME}")
    print(f"Verdict: {verdict}")
    print(f"Clean score: {clean_res['score']}")
    print(f"Messy score: {messy_res['score']}")
    print(f"Saved trace -> {out_file}")


if __name__ == "__main__":
    main()