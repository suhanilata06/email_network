import streamlit as st
import random
from collections import deque
import pandas as pd

DEPARTMENTS = ["Engineering", "Marketing", "Finance", "HR", "Executive", "Sales", "Legal"]
NAMES = [
    "Alex Chen", "Jordan Kim", "Morgan Lee", "Taylor Park", "Casey Nguyen",
    "Riley Wang", "Drew Martinez", "Sam Patel", "Quinn Johnson", "Blake Davis",
    "Avery Wilson", "Cameron Brown", "Reese Garcia", "Skyler Rodriguez", "Peyton Lopez",
    "Finley Thomas", "River Anderson", "Dakota Jackson", "Sage White", "Emery Harris",
]

# ---------------- Core Functions ---------------- #

def generate_network(node_count=20):
    nodes = [{"id": i, "name": n, "department": random.choice(DEPARTMENTS),
              "emails_sent": random.randint(20, 220), "emails_received": random.randint(20, 220)}
             for i, n in enumerate(NAMES[:node_count])]
    edges, edge_set = [], set()
    for i in range(node_count):
        for _ in range(random.randint(2, 5)):
            j = random.randint(0, node_count - 1)
            key = (min(i, j), max(i, j))
            if j != i and key not in edge_set:
                edge_set.add(key)
                edges.append({"source": i, "target": j, "weight": random.randint(1, 50)})
    return nodes, edges

def build_adj(nodes, edges):
    adj = {n["id"]: [] for n in nodes}
    for e in edges:
        adj[e["source"]].append(e["target"])
        adj[e["target"]].append(e["source"])
    return adj

def degree_centrality(nodes, edges):
    deg = {n["id"]: 0 for n in nodes}
    for e in edges:
        deg[e["source"]] += 1
        deg[e["target"]] += 1
    mx = max(deg.values(), default=1)
    return {k: v / mx for k, v in deg.items()}, deg

def closeness_centrality(nodes, edges):
    adj, cl = build_adj(nodes, edges), {}
    for src in nodes:
        dist = {src["id"]: 0}
        queue = deque([src["id"]])
        while queue:
            cur = queue.popleft()
            for nb in adj[cur]:
                if nb not in dist:
                    dist[nb] = dist[cur] + 1
                    queue.append(nb)
        total = sum(dist.values())
        cl[src["id"]] = (len(dist) - 1) / total if total else 0.0
    mx = max(cl.values(), default=1)
    return {k: v / mx for k, v in cl.items()}

def influence_score(dn, cn, nid):
    return round((dn[nid] * 0.6 + cn[nid] * 0.4) * 100, 2)

# ---------------- Streamlit UI ---------------- #

st.set_page_config(page_title="Email Network Analysis", layout="wide")

st.title("📊 Organizational Email Network Analysis")

# Sidebar controls
node_count = st.sidebar.slider("Number of Employees", 5, 20, 15)
seed = st.sidebar.number_input("Random Seed", value=42)

if st.sidebar.button("Generate Network"):
    random.seed(seed)

    nodes, edges = generate_network(node_count)
    dn, dr = degree_centrality(nodes, edges)
    cn = closeness_centrality(nodes, edges)

    enriched = [{
        "Name": n["name"],
        "Department": n["department"],
        "Degree": dr[n["id"]],
        "Degree Centrality": round(dn[n["id"]], 3),
        "Closeness Centrality": round(cn[n["id"]], 3),
        "Influence Score": influence_score(dn, cn, n["id"])
    } for n in nodes]

    df = pd.DataFrame(enriched).sort_values("Influence Score", ascending=False)

    # ---------------- Dashboard ---------------- #

    st.subheader("📌 Network Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Employees", len(nodes))
    col2.metric("Connections", len(edges))
    col3.metric("Avg Degree", round(2 * len(edges) / len(nodes), 2))

    st.divider()

    st.subheader("👥 Employee Profiles")
    st.dataframe(df, use_container_width=True)

    st.divider()

    st.subheader("🏆 Top Influencers")
    top5 = df.head(5)
    for i, row in top5.iterrows():
        st.write(f"**{row['Name']} ({row['Department']})**")
        st.progress(row["Influence Score"] / 100)

    st.divider()

    st.subheader("🏢 Department Analysis")
    dept_df = df.groupby("Department").agg({
        "Influence Score": "mean",
        "Name": "count"
    }).rename(columns={"Name": "Members"}).reset_index()

    st.dataframe(dept_df, use_container_width=True)

    st.divider()

    st.subheader("📈 Influence Distribution")
    st.bar_chart(df.set_index("Name")["Influence Score"])
