from __future__ import annotations

import argparse
import time
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Executa analise de fluxo maximo no grafo de transporte")
    parser.add_argument(
        "--graphml",
        default="data/processed/transport_graph.graphml",
        help="Arquivo GraphML do grafo",
    )
    parser.add_argument(
        "--nodes-csv",
        default="data/processed/nodes.csv",
        help="Arquivo CSV de nos com coordenadas",
    )
    parser.add_argument(
        "--out-tables",
        default="outputs/tables",
        help="Diretorio de saida para tabelas",
    )
    parser.add_argument(
        "--out-figures",
        default="outputs/figures",
        help="Diretorio de saida para figuras",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=12,
        help="Quantidade de nos candidatos para montar cenarios",
    )
    parser.add_argument(
        "--n-scenarios",
        type=int,
        default=5,
        help="Numero de cenarios automaticos origem-destino",
    )
    parser.add_argument(
        "--stress-nodes",
        type=int,
        default=3,
        help="Quantidade de nos criticos removidos no teste de robustez",
    )
    return parser.parse_args()


def load_graph(graphml_path: Path) -> nx.DiGraph:
    if not graphml_path.exists():
        raise FileNotFoundError(f"GraphML nao encontrado: {graphml_path}")

    g_raw = nx.read_graphml(graphml_path)
    g = nx.DiGraph()

    for n, attrs in g_raw.nodes(data=True):
        g.add_node(n, **attrs)

    for u, v, attrs in g_raw.edges(data=True):
        cap = float(attrs.get("capacity", 1.0))
        freq = int(float(attrs.get("trip_frequency", 1)))
        g.add_edge(u, v, capacity=cap, trip_frequency=freq)

    return g


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    import math

    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)

    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def select_scenarios(g: nx.DiGraph, nodes_df: pd.DataFrame, top_k: int, n_scenarios: int) -> list[tuple[str, str, str]]:
    """Seleciona cenarios OD diversos: evita pares reversos, plataformas duplicadas e reutilizacao de nos."""
    bet = nx.betweenness_centrality(g, normalized=True)
    deg = dict(g.degree())

    # Pontuacao combinada: grau + intermediacao
    score = {n: deg.get(n, 0) + 100 * bet.get(n, 0.0) for n in g.nodes()}
    ranked = sorted(score.items(), key=lambda x: x[1], reverse=True)[:top_k * 3]
    candidates = [node for node, _ in ranked]

    coords = nodes_df.set_index("stop_id")[["stop_lat", "stop_lon", "stop_name"]].to_dict("index")

    # Deduplicar candidatos por nome de parada (evitar plataformas duplicadas)
    seen_names: set[str] = set()
    unique_candidates: list[str] = []
    for c in candidates:
        name = str(coords.get(c, {}).get("stop_name", c))
        if name not in seen_names:
            seen_names.add(name)
            unique_candidates.append(c)
    candidates = unique_candidates

    scored_pairs: list[tuple[float, str, str]] = []
    for s, t in combinations(candidates, 2):
        if s not in coords or t not in coords:
            continue
        s_lat, s_lon = float(coords[s]["stop_lat"]), float(coords[s]["stop_lon"])
        t_lat, t_lon = float(coords[t]["stop_lat"]), float(coords[t]["stop_lon"])
        dist = haversine_km(s_lat, s_lon, t_lat, t_lon)

        if dist < 5.0:
            continue  # Ignora pares muito proximos

        if nx.has_path(g, s, t):
            scored_pairs.append((dist, s, t))

    scored_pairs.sort(key=lambda x: x[0], reverse=True)

    scenarios: list[tuple[str, str, str]] = []
    used_nodes: dict[str, int] = {}
    used_pairs: set[tuple[str, str]] = set()

    for dist, s, t in scored_pairs:
        if (s, t) in used_pairs or (t, s) in used_pairs:
            continue
        # Limita cada no a aparecer no maximo 2 vezes para forcar diversidade
        if used_nodes.get(s, 0) >= 2 or used_nodes.get(t, 0) >= 2:
            continue

        source_name = str(coords.get(s, {}).get("stop_name", s))
        sink_name = str(coords.get(t, {}).get("stop_name", t))
        name = f"cenario_{len(scenarios) + 1}_{source_name[:15]}_to_{sink_name[:15]}"
        scenarios.append((s, t, name))
        used_pairs.add((s, t))
        used_nodes[s] = used_nodes.get(s, 0) + 1
        used_nodes[t] = used_nodes.get(t, 0) + 1

        if len(scenarios) >= n_scenarios:
            break

    if not scenarios:
        raise ValueError("Nao foi possivel montar cenarios automaticamente")

    return scenarios


def build_node_lookup(nodes_df: pd.DataFrame) -> dict[str, dict[str, object]]:
    lookup: dict[str, dict[str, object]] = {}
    for _, row in nodes_df.iterrows():
        lookup[str(row["stop_id"])] = {
            "stop_name": str(row.get("stop_name", "")),
            "stop_lat": float(row.get("stop_lat", 0.0)),
            "stop_lon": float(row.get("stop_lon", 0.0)),
        }
    return lookup


def run_maxflow(
    g: nx.DiGraph,
    scenarios: list[tuple[str, str, str]],
    node_lookup: dict[str, dict[str, object]],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows: list[dict[str, object]] = []
    cut_rows: list[dict[str, object]] = []

    for source, sink, name in scenarios:
        t0 = time.perf_counter()
        flow_value, flow_dict = nx.maximum_flow(g, source, sink, flow_func=nx.algorithms.flow.edmonds_karp)
        cut_value, (s_side, t_side) = nx.minimum_cut(g, source, sink, flow_func=nx.algorithms.flow.edmonds_karp)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        cut_edges = []
        for u in s_side:
            for v in g.successors(u):
                if v in t_side:
                    cut_edges.append((u, v, g[u][v].get("capacity", 0.0)))
                    cut_rows.append(
                        {
                            "scenario": name,
                            "from_stop_id": u,
                            "from_stop_name": str(node_lookup.get(u, {}).get("stop_name", "")),
                            "to_stop_id": v,
                            "to_stop_name": str(node_lookup.get(v, {}).get("stop_name", "")),
                            "capacity": float(g[u][v].get("capacity", 0.0)),
                        }
                    )

        source_info = node_lookup.get(source, {})
        sink_info = node_lookup.get(sink, {})
        source_lat = float(source_info.get("stop_lat", 0.0))
        source_lon = float(source_info.get("stop_lon", 0.0))
        sink_lat = float(sink_info.get("stop_lat", 0.0))
        sink_lon = float(sink_info.get("stop_lon", 0.0))
        od_distance = haversine_km(source_lat, source_lon, sink_lat, sink_lon)

        rows.append(
            {
                "scenario": name,
                "source": source,
                "source_name": str(source_info.get("stop_name", "")),
                "sink": sink,
                "sink_name": str(sink_info.get("stop_name", "")),
                "od_distance_km": float(od_distance),
                "max_flow": float(flow_value),
                "min_cut": float(cut_value),
                "cut_edges_count": len(cut_edges),
                "active_edges_in_flow": int(
                    sum(1 for u in flow_dict for v, val in flow_dict[u].items() if float(val) > 0)
                ),
                "runtime_ms": float(elapsed_ms),
            }
        )

    return pd.DataFrame(rows), pd.DataFrame(cut_rows)


def stress_test(g: nx.DiGraph, scenarios: list[tuple[str, str, str]], n_remove: int) -> pd.DataFrame:
    # Intermediacao para priorizar nos criticos como gargalos de conectividade.
    bet = nx.betweenness_centrality(g, normalized=True)
    ranked_nodes = [n for n, _ in sorted(bet.items(), key=lambda x: x[1], reverse=True)]

    remove_set = ranked_nodes[:n_remove]
    g_removed = g.copy()
    g_removed.remove_nodes_from(remove_set)

    rows = []
    for source, sink, name in scenarios:
        if source not in g_removed or sink not in g_removed or not nx.has_path(g_removed, source, sink):
            rows.append(
                {
                    "scenario": name,
                    "source": source,
                    "sink": sink,
                    "removed_nodes": ",".join(remove_set),
                    "max_flow_after_removal": 0.0,
                    "status": "disconnected",
                }
            )
            continue

        flow_value, _ = nx.maximum_flow(
            g_removed,
            source,
            sink,
            flow_func=nx.algorithms.flow.edmonds_karp,
        )
        rows.append(
            {
                "scenario": name,
                "source": source,
                "sink": sink,
                "removed_nodes": ",".join(remove_set),
                "max_flow_after_removal": float(flow_value),
                "status": "ok",
            }
        )

    return pd.DataFrame(rows)


def top_central_nodes(g: nx.DiGraph, node_lookup: dict[str, dict[str, object]], n_top: int = 15) -> pd.DataFrame:
    bet = nx.betweenness_centrality(g, normalized=True)
    deg = dict(g.degree())
    ranked = sorted(g.nodes(), key=lambda n: (bet.get(n, 0.0), deg.get(n, 0)), reverse=True)[:n_top]

    rows = []
    for node in ranked:
        info = node_lookup.get(node, {})
        rows.append(
            {
                "stop_id": node,
                "stop_name": str(info.get("stop_name", "")),
                "degree": int(deg.get(node, 0)),
                "betweenness": float(bet.get(node, 0.0)),
            }
        )
    return pd.DataFrame(rows)


def plot_capacity_distribution(g: nx.DiGraph, out_path: Path) -> None:
    capacities = [float(attrs.get("capacity", 0.0)) for _, _, attrs in g.edges(data=True)]
    plt.figure(figsize=(8, 4.5))
    plt.hist(capacities, bins=30)
    plt.title("Distribuicao de capacidades nas arestas")
    plt.xlabel("Capacidade da aresta")
    plt.ylabel("Frequencia")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def plot_bottleneck_map(
    g: nx.DiGraph,
    nodes_df: pd.DataFrame,
    cut_edges_df: pd.DataFrame,
    scenario: str,
    out_path: Path,
) -> None:
    if cut_edges_df.empty:
        return

    df_nodes = nodes_df.copy()
    df_nodes = df_nodes.dropna(subset=["stop_lat", "stop_lon"])
    coord = df_nodes.set_index("stop_id")[["stop_lat", "stop_lon"]]

    plt.figure(figsize=(9, 6))
    plt.scatter(coord["stop_lon"], coord["stop_lat"], s=8, alpha=0.35, color="#8a8a8a", label="Nos da rede")

    subset = cut_edges_df[cut_edges_df["scenario"] == scenario]
    for _, row in subset.iterrows():
        u = row["from_stop_id"]
        v = row["to_stop_id"]
        if u not in coord.index or v not in coord.index:
            continue
        u_lon, u_lat = float(coord.loc[u, "stop_lon"]), float(coord.loc[u, "stop_lat"])
        v_lon, v_lat = float(coord.loc[v, "stop_lon"]), float(coord.loc[v, "stop_lat"])
        plt.plot([u_lon, v_lon], [u_lat, v_lat], color="#d7191c", linewidth=2.2, alpha=0.95)

    plt.title(f"Arestas de corte minimo - {scenario}")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def plot_network_topology(
    g: nx.DiGraph,
    nodes_df: pd.DataFrame,
    centrality_df: pd.DataFrame,
    out_path: Path,
) -> None:
    """Gera visualizacao geografica da rede completa com destaque nos nos centrais."""
    df_nodes = nodes_df.dropna(subset=["stop_lat", "stop_lon"]).copy()
    coord = df_nodes.set_index("stop_id")[["stop_lat", "stop_lon"]]

    top_ids = set(centrality_df["stop_id"].tolist()[:10])

    plt.figure(figsize=(10, 7))

    # Arestas
    for u, v in g.edges():
        if u not in coord.index or v not in coord.index:
            continue
        u_lon, u_lat = float(coord.loc[u, "stop_lon"]), float(coord.loc[u, "stop_lat"])
        v_lon, v_lat = float(coord.loc[v, "stop_lon"]), float(coord.loc[v, "stop_lat"])
        plt.plot([u_lon, v_lon], [u_lat, v_lat], color="#cccccc", linewidth=0.4, alpha=0.6)

    # Nos regulares
    regular = coord[~coord.index.isin(top_ids)]
    plt.scatter(regular["stop_lon"], regular["stop_lat"], s=6, alpha=0.5, color="#4575b4", zorder=2)

    # Nos centrais
    central = coord[coord.index.isin(top_ids)]
    plt.scatter(central["stop_lon"], central["stop_lat"], s=50, alpha=0.9, color="#d73027",
                edgecolors="black", linewidths=0.5, zorder=3, label="Top-10 centralidade")

    plt.title("Topologia da Rede BRT - Rio de Janeiro")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def progressive_robustness(
    g: nx.DiGraph,
    scenarios: list[tuple[str, str, str]],
    max_removals: int = 8,
) -> pd.DataFrame:
    """Remove nos progressivamente (por betweenness) e mede queda de fluxo."""
    bet = nx.betweenness_centrality(g, normalized=True)
    ranked_nodes = [n for n, _ in sorted(bet.items(), key=lambda x: x[1], reverse=True)]

    rows = []
    for k in range(0, max_removals + 1):
        g_test = g.copy()
        removed = ranked_nodes[:k]
        g_test.remove_nodes_from(removed)

        for source, sink, name in scenarios:
            if source not in g_test or sink not in g_test or not nx.has_path(g_test, source, sink):
                rows.append({"n_removed": k, "scenario": name, "max_flow": 0.0})
            else:
                flow_val, _ = nx.maximum_flow(g_test, source, sink, flow_func=nx.algorithms.flow.edmonds_karp)
                rows.append({"n_removed": k, "scenario": name, "max_flow": float(flow_val)})

    return pd.DataFrame(rows)


def plot_robustness_curve(robustness_df: pd.DataFrame, out_path: Path) -> None:
    """Grafico de degradacao progressiva do fluxo por cenario."""
    plt.figure(figsize=(8, 5))

    for scenario in robustness_df["scenario"].unique():
        subset = robustness_df[robustness_df["scenario"] == scenario]
        base_flow = subset[subset["n_removed"] == 0]["max_flow"].values
        if len(base_flow) == 0 or base_flow[0] == 0:
            continue
        normalized = subset["max_flow"] / base_flow[0]
        plt.plot(subset["n_removed"], normalized, marker="o", markersize=4, label=scenario)

    plt.xlabel("Numero de nos removidos (por betweenness)")
    plt.ylabel("Fluxo relativo ao original")
    plt.title("Degradacao progressiva do fluxo maximo")
    plt.legend(fontsize=7, loc="lower left")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def main() -> None:
    args = parse_args()
    out_tables = Path(args.out_tables)
    out_figures = Path(args.out_figures)
    out_tables.mkdir(parents=True, exist_ok=True)
    out_figures.mkdir(parents=True, exist_ok=True)

    g = load_graph(Path(args.graphml))
    nodes_df = pd.read_csv(args.nodes_csv, dtype={"stop_id": str})
    nodes_df["stop_lat"] = pd.to_numeric(nodes_df["stop_lat"], errors="coerce")
    nodes_df["stop_lon"] = pd.to_numeric(nodes_df["stop_lon"], errors="coerce")
    node_lookup = build_node_lookup(nodes_df)

    scenarios = select_scenarios(g, nodes_df, args.top_k, args.n_scenarios)

    maxflow_df, mincut_edges_df = run_maxflow(g, scenarios, node_lookup)
    stress_df = stress_test(g, scenarios, args.stress_nodes)
    centrality_df = top_central_nodes(g, node_lookup, n_top=15)
    robustness_prog_df = progressive_robustness(g, scenarios, max_removals=8)

    merged = maxflow_df.merge(stress_df[["scenario", "max_flow_after_removal", "status"]], on="scenario", how="left")
    merged["flow_drop_ratio"] = (
        (merged["max_flow"] - merged["max_flow_after_removal"]).clip(lower=0) / merged["max_flow"].replace(0, 1)
    )
    merged = merged.sort_values("max_flow", ascending=False).reset_index(drop=True)

    # Saidas
    maxflow_csv = out_tables / "maxflow_results.csv"
    stress_csv = out_tables / "robustness_results.csv"
    mincut_csv = out_tables / "mincut_edges.csv"
    centrality_csv = out_tables / "centrality_top_nodes.csv"
    robustness_prog_csv = out_tables / "progressive_robustness.csv"
    summary_csv = out_tables / "summary_results.csv"

    figure_capacity = out_figures / "capacity_distribution.png"
    figure_bottleneck = out_figures / "mincut_bottleneck_map.png"
    figure_topology = out_figures / "network_topology.png"
    figure_robustness = out_figures / "robustness_curve.png"

    maxflow_df.to_csv(maxflow_csv, index=False)
    stress_df.to_csv(stress_csv, index=False)
    mincut_edges_df.to_csv(mincut_csv, index=False)
    centrality_df.to_csv(centrality_csv, index=False)
    robustness_prog_df.to_csv(robustness_prog_csv, index=False)
    merged.to_csv(summary_csv, index=False)

    plot_capacity_distribution(g, figure_capacity)
    plot_bottleneck_map(g, nodes_df, mincut_edges_df, str(merged.iloc[0]["scenario"]), figure_bottleneck)
    plot_network_topology(g, nodes_df, centrality_df, figure_topology)
    plot_robustness_curve(robustness_prog_df, figure_robustness)

    print(f"Rede: {g.number_of_nodes()} nos, {g.number_of_edges()} arestas")
    print(f"Cenarios executados: {len(maxflow_df)}")
    print(f"Resultados: {out_tables}")
    print(f"Figuras: {out_figures}")


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()
