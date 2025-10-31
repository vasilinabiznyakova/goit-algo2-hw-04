from collections import deque, defaultdict

TERMINALS = ["Термінал 1", "Термінал 2"]
WAREHOUSES = ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]
STORES = [f"Магазин {i}" for i in range(1, 15)]
SOURCE, SINK = "S", "T"


# --- Helper functions ---
def add_edge(capacity, u, v, w):
    """Add directed edge u→v with capacity w and reverse edge with 0."""
    if u not in capacity:
        capacity[u] = {}
    if v not in capacity:
        capacity[v] = {}
    capacity[u][v] = capacity[u].get(v, 0) + w
    capacity[v].setdefault(u, 0)


def edmonds_karp(capacity, source, sink):
    """Return (max_flow, flow, residual) using Edmonds–Karp algorithm."""
    residual = {u: dict(vs) for u, vs in capacity.items()}
    flow = {u: {v: 0 for v in residual[u]} for u in residual}
    max_flow = 0

    while True:
        parent = {node: None for node in residual}
        parent[source] = source
        q = deque([source])

        # BFS for shortest augmenting path
        while q and parent[sink] is None:
            u = q.popleft()
            for v, cap_uv in residual[u].items():
                if cap_uv > 0 and parent[v] is None:
                    parent[v] = u
                    q.append(v)
                    if v == sink:
                        break
        if parent[sink] is None:
            break

        # Bottleneck
        bottleneck = float("inf")
        v = sink
        path = []
        while v != source:
            u = parent[v]
            bottleneck = min(bottleneck, residual[u][v])
            path.append((u, v))
            v = u
        path.reverse()

        # Augment
        for u, v in path:
            residual[u][v] -= bottleneck
            residual[v][u] = residual.get(v, {}).get(u, 0) + bottleneck
            flow.setdefault(u, {}).setdefault(v, 0)
            flow.setdefault(v, {}).setdefault(u, 0)
            flow[u][v] += bottleneck
            flow[v][u] -= bottleneck

        max_flow += bottleneck

    return max_flow, flow, residual


def print_table(title, headers, data):
    """Pretty print a table with headers."""
    print(f"\n=== {title} ===")
    if not data:
        print("(порожньо)\n")
        return
    widths = [
        max(len(str(row[i])) for row in data + [headers]) for i in range(len(headers))
    ]
    line = " | ".join(f"{headers[i]:<{widths[i]}}" for i in range(len(headers)))
    print(line)
    print("-" * len(line))
    for row in data:
        print(" | ".join(f"{str(row[i]):<{widths[i]}}" for i in range(len(headers))))
    print()


# --- Build network (strictly per assignment) ---
capacity = {}

# Terminal → Warehouse edges
TW = [
    ("Термінал 1", "Склад 1", 25),
    ("Термінал 1", "Склад 2", 20),
    ("Термінал 1", "Склад 3", 15),
    ("Термінал 2", "Склад 3", 15),
    ("Термінал 2", "Склад 4", 30),
    ("Термінал 2", "Склад 2", 10),
]

# Warehouse → Store edges
WS = [
    ("Склад 1", "Магазин 1", 15),
    ("Склад 1", "Магазин 2", 10),
    ("Склад 1", "Магазин 3", 20),
    ("Склад 2", "Магазин 4", 15),
    ("Склад 2", "Магазин 5", 10),
    ("Склад 2", "Магазин 6", 25),
    ("Склад 3", "Магазин 7", 20),
    ("Склад 3", "Магазин 8", 15),
    ("Склад 3", "Магазин 9", 10),
    ("Склад 4", "Магазин 10", 20),
    ("Склад 4", "Магазин 11", 10),
    ("Склад 4", "Магазин 12", 15),
    ("Склад 4", "Магазин 13", 5),
    ("Склад 4", "Магазин 14", 10),
]

# Source → Terminals (capacity = total outgoing from each terminal)
t1_out = sum(w for u, v, w in TW if u == "Термінал 1")  # 60
t2_out = sum(w for u, v, w in TW if u == "Термінал 2")  # 55
add_edge(capacity, SOURCE, "Термінал 1", t1_out)
add_edge(capacity, SOURCE, "Термінал 2", t2_out)

# Add the network edges
for u, v, w in TW:
    add_edge(capacity, u, v, w)
for u, v, w in WS:
    add_edge(capacity, u, v, w)

# Store → Sink with capacity equal to total incoming (non-limiting)
store_in_sum = defaultdict(int)
for _, m, w in WS:
    store_in_sum[m] += w
for m in STORES:
    add_edge(capacity, m, SINK, store_in_sum[m])

# --- Compute max flow ---
max_flow, flow, _ = edmonds_karp(capacity, SOURCE, SINK)

# --- Extract edge flows for the three tables ---
terminal_to_warehouse = [
    (t, w, f)
    for t in TERMINALS
    for w, f in flow.get(t, {}).items()
    if f > 0 and w in WAREHOUSES
]
warehouse_to_store = [
    (w, m, f)
    for w in WAREHOUSES
    for m, f in flow.get(w, {}).items()
    if f > 0 and m in STORES
]


t_w = defaultdict(int)  # terminal->warehouse contributions
w_m = defaultdict(int)  # warehouse->store flows
for t, w, f in terminal_to_warehouse:
    t_w[(t, w)] += f
for w, m, f in warehouse_to_store:
    w_m[(w, m)] += f

terminal_store_flow = defaultdict(int)
for w in WAREHOUSES:
    # list terminal contributions to this warehouse
    contrib = [(t, t_w[(t, w)]) for t in TERMINALS if t_w[(t, w)] > 0]
    if not contrib:
        continue
    # ordered store demands from this warehouse
    store_demands = [(m, w_m[(w, m)]) for (ww, m) in w_m if ww == w and w_m[(w, m)] > 0]
    # pointers
    ci = 0
    t_cur, rem = contrib[0] if contrib else (None, 0)
    for m, need in store_demands:
        while need > 0 and ci < len(contrib):
            take = min(need, rem)
            terminal_store_flow[(t_cur, m)] += take
            need -= take
            rem -= take
            if rem == 0:
                ci += 1
                if ci < len(contrib):
                    t_cur, rem = contrib[ci]

# --- Build tables ---
rows_tw = terminal_to_warehouse
rows_ws = warehouse_to_store
rows_ts = [
    (t, m, f)
    for (t, m), f in sorted(
        terminal_store_flow.items(), key=lambda x: (x[0][0], int(x[0][1].split()[-1]))
    )
]

# Print the three required tables
print_table("Потоки Термінал → Склад", ["Термінал", "Склад", "Потік (од.)"], rows_tw)
print_table("Потоки Склад → Магазин", ["Склад", "Магазин", "Потік (од.)"], rows_ws)
print_table(
    "Підсумкові потоки Термінал → Магазин",
    ["Термінал", "Магазин", "Фактичний Потік (од.)"],
    rows_ts,
)

# --- Ukrainian answers (as required) ---
total_by_terminal = defaultdict(int)
for (t, m), f in terminal_store_flow.items():
    total_by_terminal[t] += f
total_by_store = defaultdict(int)
for (t, m), f in terminal_store_flow.items():
    total_by_store[m] += f

best_terminal = max(total_by_terminal.items(), key=lambda x: x[1])[0]
zeros = [m for m in STORES if total_by_store[m] == 0]

print("=== Відповіді на запитання ===")
print(f"1) Найбільший потік товарів забезпечує: {best_terminal}")
print(
    "2) Вузькі місця: обмеження на подачу від джерела до терміналів "
    "та насичені ребра Термінал→Склад знижують загальний потік."
)
print(
    f"3) Найменше товарів отримали: {', '.join(zeros) if zeros else 'усі отримали'}. "
    "Збільшити постачання можна, якщо підвищити пропускну здатність ланок "
    "S→Термінали або Термінал→Склад."
)
print(
    "4) Так, головним вузьким місцем є обмежений вхідний потік від джерела до терміналів. "
    "Покращити ефективність можна, збільшивши ці ліміти або потужність каналів "
    "Термінал→Склад, що дозволить складам повніше забезпечити магазини."
)

# Optional: show total max flow at the end (for quick check)
print(f"\nЗагальний максимальний потік = {max_flow}")
