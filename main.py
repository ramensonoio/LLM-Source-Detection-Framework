import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd

from simulation import run_simulation
from source_detection import SourceDetector
from observation import ObserverModel


# --------------------------------------------------
# 1. ESECUZIONE DELLA SIMULAZIONE
# --------------------------------------------------

simulation = run_simulation(
    seed=42,
    source="A3"
)

G = simulation["graph"]
agents = simulation["agents"]
profiles = simulation["profiles"]
source = simulation["source"]
reached = simulation["reached"]
propagation_log = simulation["propagation_log"]
adoption_times = simulation["adoption_times"]

# --------------------------------------------------
# OSSERVATORI
# --------------------------------------------------

observer_model = ObserverModel(
    observation_rate=0.50,
    exclude_source=True
)

observed_nodes, observed_times = (
    observer_model.select_observers(
        reached_nodes=reached,
        adoption_times=adoption_times,
        source=source,
        seed=10042
    )
)

print()
print("----- OSSERVAZIONI PARZIALI -----")
print()

print(
    "Percentuale osservata:",
    "50%"
)

print(
    "Nodi osservati:",
    observed_nodes
)

print(
    "Tempi osservati:",
    observed_times
)

if len(observed_nodes) < 2:
    raise RuntimeError(
        "Numero di osservatori insufficiente."
    )


# --------------------------------------------------
# 2. PROFILI
# --------------------------------------------------

print()
print("----- PROFILI DEGLI AGENTI -----")
print()

for agent in agents:

    print(
        agent,
        "->",
        profiles[agent]["profile"],
        "| probabilità:",
        profiles[agent]["share_probability"]
    )


# --------------------------------------------------
# 3. RISULTATI DELLA PROPAGAZIONE
# --------------------------------------------------

print()
print("----- SIMULAZIONE -----")
print()

print("Sorgente iniziale:", source)
print("Profilo sorgente:", profiles[source]["profile"])

print(
    "Agenti raggiunti:",
    len(reached),
    "/",
    G.number_of_nodes()
)

print()

for event in propagation_log:

    print(
        "Step",
        event["step"],
        ":",
        event["sender"],
        "->",
        event["receiver"],
        "|",
        event["profile"],
        "| esposizione",
        event["exposure_number"],
        "| probabilità base",
        event["base_probability"],
        "| probabilità effettiva",
        event["effective_probability"],
        "|",
        event["action"]
    )


# --------------------------------------------------
# 4. SALVATAGGIO CSV
# --------------------------------------------------

df = pd.DataFrame(
    propagation_log
)

df.to_csv(
    "simulation_log.csv",
    index=False
)

print()
print(
    "File simulation_log.csv salvato correttamente."
)


# --------------------------------------------------
# 5. SOURCE DETECTION
# --------------------------------------------------

detector = SourceDetector(G)


# METODO 1: CLOSENESS

estimated_closeness, ranking_closeness = (
    detector.estimate_source_closeness(
        observed_nodes
    )
)

distance_closeness = (
    detector.distance_from_true_source(
        source,
        estimated_closeness
    )
)


# METODO 2: TEMPORALE

estimated_temporal, ranking_temporal = (
    detector.estimate_source_temporal(
        observed_nodes,
        observed_times
    )
)

distance_temporal = (
    detector.distance_from_true_source(
        source,
        estimated_temporal
    )
)

# --------------------------------------------------
# METODO 3: SIMULATION-BASED
# --------------------------------------------------

estimated_simulation, ranking_simulation = (
    detector.estimate_source_simulation_based(
        observed_nodes,
        observed_times,
        simulations_per_candidate=50,
        base_seed=5000,
        missing_penalty=5.0
    )
)

distance_simulation = (
    detector.distance_from_true_source(
        source,
        estimated_simulation
    )
)
# --------------------------------------------------
# 6. STAMPA SOURCE DETECTION
# --------------------------------------------------

print()
print("----- SOURCE DETECTION -----")
print()

print("Sorgente reale:", source)

print()

print("METODO 1 - CLOSENESS")
print(
    "Sorgente stimata:",
    estimated_closeness
)
print(
    "Distanza:",
    distance_closeness
)

if estimated_closeness == source:
    print("Risultato: CORRETTO")
else:
    print("Risultato: ERRATO")


print()

print("METODO 2 - TEMPORALE")
print(
    "Sorgente stimata:",
    estimated_temporal
)
print(
    "Distanza:",
    distance_temporal
)

if estimated_temporal == source:
    print("Risultato: CORRETTO")
else:
    print("Risultato: ERRATO")


print()
print("Ranking temporale:")

for position, (agent, error) in enumerate(
    ranking_temporal,
    start=1
):

    print(
        position,
        "-",
        agent,
        "| errore medio:",
        round(error, 3)
    )

print()

print("METODO 3 - SIMULATION-BASED")

print(
    "Sorgente stimata:",
    estimated_simulation
)

print(
    "Distanza:",
    distance_simulation
)

if estimated_simulation == source:
    print("Risultato: CORRETTO")
else:
    print("Risultato: ERRATO")


print()
print("Ranking simulation-based:")

for position, (
    agent,
    score,
    complete_match_rate
) in enumerate(
    ranking_simulation,
    start=1
):

    print(
        position,
        "-",
        agent,
        "| score medio:",
        round(score, 3),
        "| match completi:",
        round(
            complete_match_rate * 100,
            1
        ),
        "%"
    )
# --------------------------------------------------
# 7. VISUALIZZAZIONE DELLA RETE
# --------------------------------------------------

pos = nx.spring_layout(
    G,
    seed=42
)

node_colors = []

for agent in G.nodes():

    if agent == source:
        node_colors.append("red")

    elif agent in reached:
        node_colors.append("green")

    else:
        node_colors.append("lightgray")


nx.draw(
    G,
    pos,
    with_labels=True,
    node_color=node_colors,
    node_size=1800,
    font_size=11
)

plt.title(
    "Propagazione con profili comportamentali"
)

plt.show()