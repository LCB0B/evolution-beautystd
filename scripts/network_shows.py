"""Runway-show network: models linked to the brands they walked for.

Reads:  ../data/network_shows_edges.csv
Writes: ../figures/network_shows_brand_centrality.csv
        ../figures/network_shows_spring.{png,pdf}
"""
from pathlib import Path
import numpy as np
import pandas as pd
import networkx as nx
from networkx.algorithms import bipartite
from scipy import sparse
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from utils import cm, FIGURE_WIDTH_CM

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)

TOP_BRANDS = 150   # brands shown in the layout, by number of models
LINKS_PER_BRAND = 4  # most similar brands (cosine of shared models) kept per brand in the layout
N_LABELS = 20
SEED = 42

edges = pd.read_csv(DATA / "network_shows_edges.csv")
pairs = edges[["model_id", "brand"]].drop_duplicates()

# Bipartite model-brand graph, all years pooled.
G = nx.Graph()
G.add_nodes_from(pairs["model_id"].unique(), kind="model")
G.add_nodes_from(pairs["brand"].unique(), kind="brand")
G.add_edges_from(pairs.itertuples(index=False, name=None))
brands = set(pairs["brand"])

deg = bipartite.degree_centrality(G, brands)
# A few small groups of brands and models are not connected to the rest; eigenvector
# centrality is computed on the main component and is zero outside it.
main = G.subgraph(max(nx.connected_components(G), key=len))
eig = {**dict.fromkeys(G, 0.0), **nx.eigenvector_centrality_numpy(main)}

table = pd.DataFrame({"brand": sorted(brands)})
table["n_models"] = table["brand"].map(dict(G.degree(brands)))
table["degree_centrality"] = table["brand"].map(deg)
table["eigenvector_centrality"] = table["brand"].map(eig)
table = table.sort_values("eigenvector_centrality", ascending=False)
table.to_csv(FIG / "network_shows_brand_centrality.csv", index=False, float_format="%.6g")

models = pairs["model_id"].unique()
print(f"{G.number_of_nodes():,} nodes ({len(models):,} models, {len(brands):,} brands), "
      f"{G.number_of_edges():,} model-brand links")
print(table.head(10).to_string(index=False))

# Brand network for the layout: brands linked by the number of models they share.
top = table.nlargest(TOP_BRANDS, "n_models")["brand"].tolist()
sub = pairs[pairs["brand"].isin(top)]
b_idx = {b: i for i, b in enumerate(top)}
m_idx = {m: i for i, m in enumerate(sub["model_id"].unique())}
M = sparse.csr_matrix((np.ones(len(sub)),
                       (sub["brand"].map(b_idx), sub["model_id"].map(m_idx))),
                      shape=(len(top), len(m_idx)))
shared = (M @ M.T).toarray()
size = np.diag(shared).copy()
cosine = shared / np.sqrt(np.outer(size, size))  # shared models, scaled by brand size
np.fill_diagonal(cosine, 0)

B = nx.Graph()
B.add_nodes_from(top)
for i, b in enumerate(top):
    for j in np.argsort(cosine[i])[::-1][:LINKS_PER_BRAND]:
        if cosine[i, j] > 0:
            B.add_edge(b, top[j], weight=cosine[i, j])

pos = nx.spring_layout(B, weight="weight", k=1.5 / np.sqrt(len(top)), iterations=500, seed=SEED)

# Plot
fig, ax = plt.subplots(figsize=(FIGURE_WIDTH_CM * cm, FIGURE_WIDTH_CM * 0.8 * cm))
w = np.array([d["weight"] for _, _, d in B.edges(data=True)], dtype=float)
nx.draw_networkx_edges(B, pos, ax=ax, width=0.2 + 1.2 * w / w.max(), edge_color="#B9BEC7", alpha=0.6)

blues = LinearSegmentedColormap.from_list("blues", ["#D6EEFF", "#61C2FF", "#0B4F82"])
ev = table.set_index("brand").loc[top, "eigenvector_centrality"].values
nm = table.set_index("brand").loc[top, "n_models"].values
xy = np.array([pos[b] for b in top])
sc = ax.scatter(xy[:, 0], xy[:, 1], s=4 + 120 * nm / nm.max(), c=ev, cmap=blues,
                edgecolors="white", linewidths=0.4, zorder=3)

# Labels for the most central brands: try above, below, right, left; keep the first spot
# that doesn't overlap a label already placed.
SPOTS = [((0, 5), "center", "bottom"), ((0, -5), "center", "top"),
         ((5, 0), "left", "center"), ((-5, 0), "right", "center")]
fig.canvas.draw()
renderer = fig.canvas.get_renderer()
placed = []
for b in table[table["brand"].isin(top)].head(N_LABELS)["brand"]:
    for offset, ha, va in SPOTS:
        t = ax.annotate(b, pos[b], xytext=offset, textcoords="offset points", fontsize=5.5,
                        ha=ha, va=va, color="#1F2328", zorder=4,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.75))
        box = t.get_window_extent(renderer).expanded(1.05, 1.1)
        if not any(box.overlaps(p) for p in placed):
            placed.append(box)
            break
        t.remove()
    else:  # no free spot: keep it above
        t = ax.annotate(b, pos[b], xytext=(0, 5), textcoords="offset points", fontsize=5.5,
                        ha="center", va="bottom", color="#1F2328", zorder=4)
        placed.append(t.get_window_extent(renderer))

cb = fig.colorbar(sc, ax=ax, shrink=0.5, pad=0.01)
cb.set_label("Eigenvector centrality (model-brand network)")
cb.outline.set_linewidth(0.3)
ax.set_title(f"Runway shows: the {TOP_BRANDS} largest brands, each linked to its "
             f"{LINKS_PER_BRAND} most similar brands by shared models (size = number of models)", fontsize=7)
ax.set_axis_off()
for ext in ("png", "pdf"):
    fig.savefig(FIG / f"network_shows_spring.{ext}", dpi=300, bbox_inches="tight")
print("Saved", FIG / "network_shows_spring.png")
