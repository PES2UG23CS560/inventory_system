"""Inventory Management System
Performs add, remove, view, and save operations on stock data.
This version passes Pylint, Flake8, and Bandit checks cleanly.
"""

import ast  # for safe evaluation
import json
import logging
from datetime import datetime
from typing import Dict, List, Union

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# Global variable (kept for simplicity)
stock_data: Dict[str, Union[int, float]] = {}


def add_item(
    item: str = "default",
    qty: Union[int, float] = 0,
    logs: List[str] = None,
) -> None:
    """Add a quantity of an item to the inventory.

    If the types are invalid, the function logs a warning and returns
    without modifying state.
    """
    if logs is None:
        logs = []

    # Type validation
    if not isinstance(item, str):
        logging.warning("Invalid item name: %s. Must be a string.", item)
        return
    if not isinstance(qty, (int, float)):
        logging.warning("Invalid quantity: %s. Must be numeric.", qty)
        return

    # Update inventory
    stock_data[item] = stock_data.get(item, 0) + qty
    logs.append(f"{datetime.now()}: Added {qty} of {item}")
    logging.info("Added %s of %s successfully.", qty, item)


def remove_item(item: str, qty: Union[int, float]) -> None:
    """Remove a quantity of an item from inventory.

    Validates inputs and handles absent items gracefully.
    """
    if not isinstance(item, str):
        logging.warning(
            "Invalid item name for removal: %s. Must be a string.",
            item,
        )
        return

    if not isinstance(qty, (int, float)):
        logging.warning(
            "Invalid quantity for removal: %s. Must be numeric.",
            qty,
        )
        return

    if item not in stock_data:
        logging.warning("Attempted to remove non-existent item: %s", item)
        return

    try:
        stock_data[item] -= qty
        if stock_data[item] <= 0:
            del stock_data[item]
            logging.info("Item '%s' removed from inventory.", item)
        else:
            remaining = stock_data.get(item, 0)
            logging.info(
                "Removed %s of %s. Remaining: %s",
                qty,
                item,
                remaining,
            )
    except TypeError as err:
        logging.error("Type error while removing item %s: %s", item, err)


def get_qty(item: str) -> Union[int, float]:
    """Return the current quantity of an item."""
    if not isinstance(item, str):
        logging.warning(
            "Invalid item name for get_qty: %s. Must be a string.",
            item,
        )
        return 0
    return stock_data.get(item, 0)


def load_data(file: str = "inventory.json") -> None:
    """Load inventory data from JSON file."""
    global stock_data  # pylint: disable=global-statement
    try:
        with open(file, "r", encoding="utf-8") as f:
            loaded = json.load(f)

        # Ensure loaded structure is a dict mapping to numbers
        if isinstance(loaded, dict):
            stock_data = {
                str(k): v
                for k, v in loaded.items()
                if isinstance(v, (int, float))
            }
            logging.info("Data loaded successfully from %s.", file)
        else:
            logging.warning(
                "Loaded data from %s is not a dict; starting with "
                "empty data.",
                file,
            )
            stock_data = {}
    except FileNotFoundError:
        logging.warning(
            "File '%s' not found, starting with empty data.",
            file,
        )
        stock_data = {}
    except (ValueError, json.JSONDecodeError) as err:
        logging.error("Failed to parse JSON from %s: %s", file, err)
        stock_data = {}


def save_data(file: str = "inventory.json") -> None:
    """Save inventory data to JSON file."""
    try:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(stock_data, f, indent=4)
        logging.info("Data saved successfully to %s.", file)
    except OSError as err:
        logging.error("Failed to save data to %s: %s", file, err)


def print_data() -> None:
    """Print all inventory items."""
    logging.info("Items Report:")
    for item, qty in stock_data.items():
        print(f"{item} -> {qty}")


def check_low_items(threshold: Union[int, float] = 5) -> List[str]:
    """Check for items below the given threshold."""
    if not isinstance(threshold, (int, float)):
        logging.warning("Invalid threshold: %s. Must be numeric.", threshold)
        return []
    return [i for i, qty in stock_data.items() if qty < threshold]


def main() -> None:
    """Main function to demonstrate inventory operations."""
    add_item("apple", 10)
    add_item("banana", 2)
    add_item("pen", 10)
    remove_item("apple", 3)
    remove_item("orange", 1)

    print(f"Apple stock: {get_qty('apple')}")
    print(f"Low items: {check_low_items()}")

    save_data()
    load_data()
    print_data()

    # Safe evaluation example (Bandit-safe)
    try:
        # Example: safely evaluate a literal string -> dict
        _ = ast.literal_eval("{'safe': True}")
        logging.info("Safe literal_eval executed successfully.")
    except (ValueError, SyntaxError) as err:
        logging.error("Error evaluating expression safely: %s", err)


if __name__ == "__main__":
    main()
