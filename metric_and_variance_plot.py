import json                          # reads .json files
from pathlib import Path             # handles folder names
import matplotlib.pyplot as plt      # draws the figure
import matplotlib.dates as mdates    # formats the time axis
import pandas as pd                  # works with tables

RUN = "ex3_bernard_v3_model_b"
DOLORES = f"{RUN}/personas/Dolores Abernathy/bootstrap_memory/associative_memory/nodes_dolores_modelB.json"
MAEVE = f"{RUN}/personas/Maeve Millay/bootstrap_memory/associative_memory/nodes.json"


def load(path):
    """Turn one nodes.json into a table with one row per memory."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    table = pd.DataFrame(list(data.values()))          # one row per node
    table["time"] = pd.to_datetime(table["created"])   # text -> real time
    return table.sort_values("time")                   # oldest first


def cohens_d(a, b):
    """Difference in means, divided by the pooled standard deviation."""
    pooled_var = ((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(a) + len(b) - 2)
    if pooled_var == 0:                  # all scores identical, d is undefined
        return float("nan")
    return (a.mean() - b.mean()) / pooled_var ** 0.5


agents = {"Dolores (negativity bias)": load(DOLORES), "Maeve (control)": load(MAEVE)}
dolores, maeve = agents.values()

# None means "all memory types"
types = {"All memories": None, "Thoughts only": "thought"}
# each period is (from, up to but not including), as clock times
periods = {"Whole run": ("00:00", "24:00"),
           "Before 16:00": ("00:00", "16:00"),
           "From 16:00": ("16:00", "24:00")}


def select(table, memory_type, start="00:00", end="24:00"):
    """Return the valence scores for one memory type and time period."""
    if memory_type:
        table = table[table["type"] == memory_type]
    clock = table["time"].dt.strftime("%H:%M")         # e.g. "08:15"
    return table[(clock >= start) & (clock < end)]["valence"].dropna()


# ---- statistics ----
for type_name, memory_type in types.items():
    print(f"\n=== {type_name} ===")
    for period_name, (start, end) in periods.items():
        d_val = select(dolores, memory_type, start, end)
        m_val = select(maeve, memory_type, start, end)
        print(f"{period_name}:")
        if d_val.empty and m_val.empty:                # run never reached this period
            print("  no data in this period, skipped")
            continue                                   # go to the next period
        for name, val in (("Dolores", d_val), ("Maeve  ", m_val)):
            if val.empty:
                print(f"  {name} n=0")
            else:
                sd = f"{val.std():.2f}" if len(val) > 1 else "not possible (n=1)"
                print(f"  {name} n={len(val)}, mean={val.mean():.2f}, sd={sd}")
        if len(d_val) > 1 and len(m_val) > 1:          # d needs 2+ scores per agent
            print(f"  Cohen's d (Dolores - Maeve) = {cohens_d(d_val, m_val):.2f}")
        else:
            print("  Cohen's d: not enough data")

# ---- choose the block size for the plot from the length of the run ----
all_times = pd.concat([dolores["time"], maeve["time"]])
all_times = all_times[all_times.dt.hour >= 7]
hours = (all_times.max() - all_times.min()).total_seconds() / 3600
minutes = 5 if hours <= 3 else 30        # short run: smaller blocks
print(f"\nPlot uses blocks of {minutes} minutes")

# ---- figure: two plots above each other, same scales ----
fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True, sharey=True)

for ax, (type_name, memory_type) in zip(axes, types.items()):
    for label, table in agents.items():
        if memory_type:
            table = table[table["type"] == memory_type]
        table = table[table["time"].dt.hour >= 7]      # plot from 07:00 onwards
        if table.empty:                                # nothing to draw
            continue
        # mean valence in each block of in-game time
        means = table.set_index("time")["valence"].resample(f"{minutes}min").mean()
        ax.plot(means.index, means.values, marker="o", label=label)
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.8)   # neutral line
    ax.set_title(type_name)
    ax.set_ylabel(f"Mean valence per {minutes} min")
    ax.legend()

axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))  # time only
axes[1].set_xlabel("In-game time")
fig.tight_layout()
output = f"dolores_vs_maeve_{Path(RUN).name}.png"   # one image per run
fig.savefig(output, dpi=150)
print(f"\nSaved {output}")