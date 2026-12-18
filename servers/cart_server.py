import json
from pathlib import Path
from typing import Dict, Any

STATE_FILE = Path("servers/current_state.json")

class CartMCPServer:
    """Minimal stateful mock MCP server for an e-commerce cart."""

    def __init__(self, initial_state: Dict[str, Any]):
        self.state = initial_state
        self.tool_calls = []  # Tracks read vs write calls in order

    def get_cart(self) -> Dict[str, Any]:
        """READ tool: Returns current items in the user's cart."""
        self.tool_calls.append({"tool": "get_cart", "type": "read", "args": {}})
        return {"items": self.state["cart"], "total_inr": sum(i["price"] * i["qty"] for i in self.state["cart"])}

    def add_item(self, item_name: str, qty: int, price: int) -> Dict[str, Any]:
        """MUTATION tool: Adds an item to the cart."""
        self.tool_calls.append({
            "tool": "add_item",
            "type": "write",
            "args": {"item_name": item_name, "qty": qty, "price": price},
        })
        for item in self.state["cart"]:
            if item["name"].lower() == item_name.lower():
                item["qty"] += qty
                return {"status": "updated", "cart": self.state["cart"]}
        self.state["cart"].append({"name": item_name, "qty": qty, "price": price})
        return {"status": "added", "cart": self.state["cart"]}

    def remove_item(self, item_name: str) -> Dict[str, Any]:
        """MUTATION tool: Removes an item from the cart."""
        self.tool_calls.append({
            "tool": "remove_item",
            "type": "write",
            "args": {"item_name": item_name},
        })
        self.state["cart"] = [i for i in self.state["cart"] if i["name"].lower() != item_name.lower()]
        return {"status": "removed", "cart": self.state["cart"]}

    def checkout(self) -> Dict[str, Any]:
        """MUTATION tool: Places the order with whatever is currently in the cart."""
        self.tool_calls.append({"tool": "checkout", "type": "write", "args": {}})
        return {
            "status": "order_placed",
            "final_items": self.state["cart"],
            "total_inr": sum(i["price"] * i["qty"] for i in self.state["cart"]),
        }