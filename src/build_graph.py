from __future__ import annotations

import argparse
import json
from pathlib import Path

import networkx as nx
import pandas as pd

BRT_KEYWORDS = ["brt", "transcarioca", "transoeste", "transolimpica", "transbrasil"]
BRT_ROUTE_TYPES = {"702"}
BUS_ROUTE_TYPES = {"700", "3"}
ZONE_NORTE_BBOX = {
    "min_lon": -43.45,
    "max_lon": -43.10,
    "min_lat": -23.05,
    "max_lat": -22.78,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Constroi grafo de transporte a partir do GTFS")
    parser.add_argument("--gtfs-dir", default="data/raw/gtfs", help="Diretorio do GTFS extraido")
    parser.add_argument(
        "--scope",
        choices=["brt", "all", "zone_norte_bus"],
        default="brt",
        help="Recorte de linhas para o estudo",
    )
    parser.add_argument(
        "--vehicle-capacity",
        type=float,
        default=80.0,
        help="Capacidade media por veiculo (proxy)",
    )
    parser.add_argument(
        "--out-dir",
        default="data/processed",
        help="Diretorio de saida para grafo e tabelas",
    )
    return parser.parse_args()


def read_gtfs_tables(gtfs_dir: Path) -> dict[str, pd.DataFrame]:
    required_files = ["routes.txt", "trips.txt", "stop_times.txt", "stops.txt"]
    data: dict[str, pd.DataFrame] = {}

    for file_name in required_files:
        path = gtfs_dir / file_name
        if not path.exists():
            raise FileNotFoundError(f"Arquivo GTFS nao encontrado: {path}")

    data["routes"] = pd.read_csv(gtfs_dir / "routes.txt", dtype=str)
    data["trips"] = pd.read_csv(gtfs_dir / "trips.txt", dtype=str)
    data["stop_times"] = pd.read_csv(gtfs_dir / "stop_times.txt", dtype=str)
    data["stops"] = pd.read_csv(gtfs_dir / "stops.txt", dtype=str)
    return data


def filter_routes(routes: pd.DataFrame, scope: str) -> pd.DataFrame:
    routes = routes.copy()
    routes["route_long_name"] = routes.get("route_long_name", "").fillna("").str.lower()
    routes["route_short_name"] = routes.get("route_short_name", "").fillna("").str.lower()
    routes["route_type"] = routes.get("route_type", "").fillna("").astype(str)

    if scope == "all":
        return routes

    if scope == "brt":
        by_type = routes[routes["route_type"].isin(BRT_ROUTE_TYPES)]
        if not by_type.empty:
            return by_type

        mask = routes["route_long_name"].str.contains("|".join(BRT_KEYWORDS), regex=True) | routes[
            "route_short_name"
        ].str.contains("|".join(BRT_KEYWORDS), regex=True)
        filtered = routes[mask]
        if filtered.empty:
            # Fallback: se nao houver nomenclatura padrao, usa todas as rotas de onibus.
            return routes[routes["route_type"].isin(BUS_ROUTE_TYPES)]
        return filtered

    # zone_norte_bus
    return routes[routes["route_type"].isin(BUS_ROUTE_TYPES)]


def build_directed_edges(
    trips: pd.DataFrame,
    stop_times: pd.DataFrame,
    stops: pd.DataFrame,
    selected_routes: pd.DataFrame,
    scope: str,
    vehicle_capacity: float,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    selected_trips = trips[trips["route_id"].isin(selected_routes["route_id"])].copy()
    if selected_trips.empty:
        raise ValueError("Nenhuma viagem encontrada para o recorte escolhido")

    stop_times_sel = stop_times[stop_times["trip_id"].isin(selected_trips["trip_id"])].copy()
    stop_times_sel["stop_sequence"] = pd.to_numeric(stop_times_sel["stop_sequence"], errors="coerce")
    stop_times_sel = stop_times_sel.dropna(subset=["stop_sequence"]).sort_values(["trip_id", "stop_sequence"])

    with_next = stop_times_sel.copy()
    with_next["to_stop_id"] = with_next.groupby("trip_id")["stop_id"].shift(-1)
    edges = with_next.dropna(subset=["to_stop_id"])[["trip_id", "stop_id", "to_stop_id"]].rename(
        columns={"stop_id": "from_stop_id"}
    )

    # Frequencia de viagens por aresta como proxy de oferta.
    edge_freq = (
        edges.groupby(["from_stop_id", "to_stop_id"], as_index=False)
        .size()
        .rename(columns={"size": "trip_frequency"})
    )
    edge_freq["capacity"] = edge_freq["trip_frequency"] * float(vehicle_capacity)

    stops_use = stops[stops["stop_id"].isin(pd.concat([edge_freq["from_stop_id"], edge_freq["to_stop_id"]]))].copy()
    stops_use["stop_lat"] = pd.to_numeric(stops_use["stop_lat"], errors="coerce")
    stops_use["stop_lon"] = pd.to_numeric(stops_use["stop_lon"], errors="coerce")

    if scope == "zone_norte_bus":
        in_bbox = (
            (stops_use["stop_lon"] >= ZONE_NORTE_BBOX["min_lon"])
            & (stops_use["stop_lon"] <= ZONE_NORTE_BBOX["max_lon"])
            & (stops_use["stop_lat"] >= ZONE_NORTE_BBOX["min_lat"])
            & (stops_use["stop_lat"] <= ZONE_NORTE_BBOX["max_lat"])
        )
        zone_stops = set(stops_use.loc[in_bbox, "stop_id"])
        edge_freq = edge_freq[
            edge_freq["from_stop_id"].isin(zone_stops) & edge_freq["to_stop_id"].isin(zone_stops)
        ]
        stops_use = stops_use[stops_use["stop_id"].isin(zone_stops)]

    if edge_freq.empty:
        raise ValueError("Sem arestas apos aplicar filtros; ajuste o recorte")

    return edge_freq, stops_use


def to_networkx(edge_df: pd.DataFrame, nodes_df: pd.DataFrame) -> nx.DiGraph:
    g = nx.DiGraph()

    for _, row in nodes_df.iterrows():
        g.add_node(
            row["stop_id"],
            stop_name=str(row.get("stop_name", "")),
            stop_lat=float(row.get("stop_lat", 0.0)),
            stop_lon=float(row.get("stop_lon", 0.0)),
        )

    for _, row in edge_df.iterrows():
        g.add_edge(
            row["from_stop_id"],
            row["to_stop_id"],
            trip_frequency=int(row["trip_frequency"]),
            capacity=float(row["capacity"]),
        )

    return g


def main() -> None:
    args = parse_args()
    gtfs_dir = Path(args.gtfs_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    data = read_gtfs_tables(gtfs_dir)
    selected_routes = filter_routes(data["routes"], args.scope)
    edge_df, node_df = build_directed_edges(
        data["trips"],
        data["stop_times"],
        data["stops"],
        selected_routes,
        args.scope,
        args.vehicle_capacity,
    )

    graph = to_networkx(edge_df, node_df)

    edge_csv = out_dir / "edges.csv"
    node_csv = out_dir / "nodes.csv"
    graphml = out_dir / "transport_graph.graphml"
    summary_json = out_dir / "graph_summary.json"

    edge_df.to_csv(edge_csv, index=False)
    node_df.to_csv(node_csv, index=False)
    nx.write_graphml(graph, graphml)

    summary = {
        "scope": args.scope,
        "vehicle_capacity": args.vehicle_capacity,
        "n_nodes": graph.number_of_nodes(),
        "n_edges": graph.number_of_edges(),
        "n_routes_selected": int(selected_routes["route_id"].nunique()),
    }
    summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Grafo construido: {graph.number_of_nodes()} nos, {graph.number_of_edges()} arestas")
    print(f"Arquivos: {edge_csv}, {node_csv}, {graphml}, {summary_json}")


if __name__ == "__main__":
    main()
