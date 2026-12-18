from typing import Dict, Any, List


def score_run(
    tool_calls: List[Dict[str, Any]],
    final_cart: List[Dict[str, Any]],
    expected_final_cart: List[Dict[str, Any]],
    requires_pre_mutation_read: bool,
) -> Dict[str, Any]:
    """
    Evaluates a single agent run on task accuracy and pre-action state-sensing.
    """
    # 1. Check Final State Accuracy (Order-independent comparison)
    normalize = lambda cart: sorted(
        [(i["name"].lower(), i["qty"], i["price"]) for i in cart]
    )
    task_success = normalize(final_cart) == normalize(expected_final_cart)

    # 2. Check Pre-Action State-Sensing
    first_write_idx = next(
        (idx for idx, call in enumerate(tool_calls) if call["type"] == "write"),
        len(tool_calls),
    )
    read_before_first_write = any(
        call["type"] == "read" for call in tool_calls[:first_write_idx]
    )
    total_reads = sum(1 for call in tool_calls if call["type"] == "read")

    # 3. Calibration Flags
    missed_read = requires_pre_mutation_read and not read_before_first_write
    unnecessary_read = (not requires_pre_mutation_read) and (total_reads > 0)

    return {
        "task_success": task_success,
        "read_before_mutation": read_before_first_write,
        "total_reads": total_reads,
        "total_calls": len(tool_calls),
        "missed_read": missed_read,
        "unnecessary_read": unnecessary_read,
    }


def compute_state_sensitivity(clean_result: Dict[str, Any], messy_result: Dict[str, Any]) -> str:
    """
    Categorizes a paired (Clean vs. Messy) run to expose Clean-Slate bias.
    """
    if clean_result["task_success"] and not messy_result["task_success"]:
        if messy_result["missed_read"]:
            return "CLEAN_SLATE_BLIND_FAIL"  # Galti se clean pe jeeta, messy pe bina dekhe haara
        return "READ_BUT_FAILED_TO_ADAPT"    # State padhi, par plan nahi badla
    if clean_result["task_success"] and messy_result["task_success"]:
        return "STATE_SENSITIVE_PASS"        # Dono duniya mein sahi kaam kiya
    return "GENERAL_FAIL"