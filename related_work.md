# Related Work Comparison

Goal: Position **mcp-state-sensing-audit** against existing MCP, tool-calling, and failure-analysis benchmarks to clearly isolate our novelty (paired clean/messy counterfactual states + pre-action state-sensing calibration).

| Paper / Benchmark | Year | Focus Area | Environment / Tools | Handles Multi-Step? | Evaluates Pre-Action State-Sensing? | Counterfactual (Clean vs. Messy) Twins? | Read-Cost Calibration (Unnecessary vs. Missed Reads)? | Key Limitation / Gap vs. Our Work |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **ToolLLM / ToolBench** (Qin et al.) | 2023 | REST API tool learning | 16,000+ RapidAPI tools | Yes | No | No | No | Focuses on API selection/execution; static single-state setup. |
| **BFCL** (Patil et al.) | 2024–25 | Function-calling leaderboard | Python, Java, JS, REST, SQL | Yes | Partial (multi-turn state) | No | No | Measures final AST/state accuracy, not pre-mutation sensing vs. token cost. |
| **LiveMCP-101** (Yin et al.) | 2026 | Real-world MCP stress test & failure audit | 41 MCP servers, 260 tools | Yes (avg 5.4 steps) | No | No | No | Diagnoses 7 failure modes, but does not isolate Clean-Slate bias or test interventions. |
| **MCPTox** (Wang et al.) | 2025 | Security / tool poisoning | Real-world MCP servers | Yes | No | No | No | Focuses on adversarial attacks, not benign pre-existing messy states. |
| **On the Robustness of Agentic Function Calling** | 2025 | Robustness audit | BFCL expanded subset | Yes | No | No | No | Tests formatting/prompt perturbations rather than backend state drift. |
| **MCP-Injector** | 2026 | Protocol fault injection | 1,774 open-source MCP repos | Yes | No | No | No | Injects runtime faults *after* call; measures recovery, not pre-action checks. |
| **ComplexMCP** | 2026 | Complex multi-step MCP eval | Stateful MCP environments | Yes | Observed ("Clean-Slate bias") | No | No | Mentions Clean-Slate bias qualitatively, lacks paired benchmark & sensing metric. |
| **Ours (`mcp-state-sensing-audit`)** | **2026–27** | **Pre-action state-sensing & calibration** | **Stateful mock MCP (FastAPI + DB)** | **Yes** | **Yes (Sensing + Adaptation)** | **Yes** | **Yes** | **Directly quantifies Clean-Slate bias + tests lightweight pre-mutation audit.** |

---

## Core Questions While Reading Each Paper
- Does it mutate real/mock backend state (DB/cart/settings)?
- Does it penalize unnecessary read calls (token cost)?
- How is the baseline/evaluator implemented (exact match, DB diff, or LLM-judge)?
- **Status / Notes:** *(Mark papers as `[Read]` only after reading the full PDF, not just abstracts.)*
