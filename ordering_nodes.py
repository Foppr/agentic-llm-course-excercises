
import json
import re

# Input and output file paths
input_file = "nodes.json"
output_file = "nodes_reordered_dolores_ex4.json"

# Load the original JSON file
with open(input_file, "r", encoding="utf-8") as file:
    data = json.load(file)

# Sort node keys by their numeric suffix
def node_number(key):
    match = re.fullmatch(r"node_(\d+)", key)
    if match:
        return int(match.group(1))
    return None

# Reorder node entries numerically, preserving other top-level entries
node_items = [
    (key, value) for key, value in data.items()
    if node_number(key) is not None
]

other_items = [
    (key, value) for key, value in data.items()
    if node_number(key) is None
]

node_items.sort(key=lambda item: node_number(item[0]))

# Put sorted nodes first, followed by any other top-level entries
reordered_data = dict(node_items + other_items)

# Save the reordered JSON
with open(output_file, "w", encoding="utf-8") as file:
    json.dump(
        reordered_data,
        file,
        indent=2,
        ensure_ascii=False
    )

print(f"Successfully reordered {len(node_items)} nodes.")
print(f"Output saved to: {output_file}")
