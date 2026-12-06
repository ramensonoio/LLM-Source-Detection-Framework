import networkx as nx
import random


# --------------------------------------------------
# PROFILI DEGLI AGENTI
# --------------------------------------------------

PROFILES = {
    "A0": {"profile": "prudente", "share_probability": 0.30},
    "A1": {"profile": "scettico", "share_probability": 0.15},
    "A2": {"profile": "fiducioso", "share_probability": 0.70},
    "A3": {"profile": "neutrale", "share_probability": 0.50},
    "A4": {"profile": "impulsivo", "share_probability": 0.85},
    "A5": {"profile": "fiducioso", "share_probability": 0.70},
    "A6": {"profile": "impulsivo", "share_probability": 0.85},
    "A7": {"profile": "prudente", "share_probability": 0.30},
    "A8": {"profile": "neutrale", "share_probability": 0.50},
    "A9": {"profile": "scettico", "share_probability": 0.15},
}


# --------------------------------------------------
# COLLEGAMENTI DELLA RETE
# --------------------------------------------------

CONNECTIONS = [
    ("A0", "A1"),
    ("A0", "A2"),
    ("A1", "A3"),
    ("A1", "A4"),
    ("A2", "A4"),
    ("A2", "A5"),
    ("A3", "A6"),
    ("A4", "A6"),
    ("A4", "A7"),
    ("A5", "A7"),
    ("A6", "A8"),
    ("A7", "A8"),
    ("A7", "A9"),
    ("A8", "A9"),
]


# --------------------------------------------------
# CREAZIONE DELLA RETE
# --------------------------------------------------

def create_network():

    graph = nx.Graph()

    agents = [f"A{i}" for i in range(10)]

    graph.add_nodes_from(agents)
    graph.add_edges_from(CONNECTIONS)

    return graph, agents


# --------------------------------------------------
# ESECUZIONE DI UNA SIMULAZIONE
# --------------------------------------------------

def run_simulation(seed=42, source="A3"):

    graph, agents = create_network()

    if source not in graph:
        raise ValueError(
            f"La sorgente {source} non esiste nella rete."
        )

    random.seed(seed)

    exposures = {
        agent: 0
        for agent in agents
    }

    exposures[source] = 1

    reached = {source}

    queue = [
        (source, 0)
    ]

    propagation_log = []

    while queue:

        current_agent, step = queue.pop(0)

        neighbors = list(
            graph.neighbors(current_agent)
        )

        for neighbor in neighbors:

            # Se ha già condiviso il contenuto,
            # non deve essere nuovamente attivato
            if neighbor in reached:
                continue

            exposures[neighbor] += 1

            exposure_number = exposures[neighbor]

            profile = PROFILES[neighbor]["profile"]

            base_probability = (
                PROFILES[neighbor]["share_probability"]
            )

            # Ogni esposizione successiva aumenta
            # la probabilità di condivisione del 10%
            exposure_bonus = (
                0.10 * (exposure_number - 1)
            )

            effective_probability = min(
                base_probability + exposure_bonus,
                0.95
            )

            random_value = random.random()

            if random_value < effective_probability:

                action = "SHARE"

                reached.add(neighbor)

                queue.append(
                    (neighbor, step + 1)
                )

            else:

                action = "IGNORE"

            propagation_log.append({
                "step": step + 1,
                "sender": current_agent,
                "receiver": neighbor,
                "profile": profile,
                "exposure_number": exposure_number,
                "random_value": round(
                    random_value,
                    3
                ),
                "base_probability": base_probability,
                "effective_probability": round(
                    effective_probability,
                    2
                ),
                "action": action
            })

    # --------------------------------------------------
    # TEMPI DI ADOZIONE
    # --------------------------------------------------

    adoption_times = {}

    for event in propagation_log:

        if event["action"] == "SHARE":

            receiver = event["receiver"]

            if receiver not in adoption_times:

                adoption_times[receiver] = (
                    event["step"]
                )

    return {
        "graph": graph,
        "agents": agents,
        "profiles": PROFILES,
        "source": source,
        "reached": reached,
        "exposures": exposures,
        "propagation_log": propagation_log,
        "adoption_times": adoption_times
    }