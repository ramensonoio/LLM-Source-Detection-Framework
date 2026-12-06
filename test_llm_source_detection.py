from llm_simulation import run_llm_simulation
from observation import ObserverModel
from source_detection import SourceDetector


# --------------------------------------------------
# 1. SIMULAZIONE LLM
# --------------------------------------------------

simulation = run_llm_simulation(
    source="A3",
    verbose=False
)


G = simulation["graph"]
source = simulation["source"]
reached = simulation["reached"]
adoption_times = simulation["adoption_times"]


# --------------------------------------------------
# 2. STAMPA CASCATA
# --------------------------------------------------

print()
print("======================================")
print("          CASCATA LLM")
print("======================================")
print()

print(
    "Sorgente reale:",
    source
)

print(
    "Agenti raggiunti:",
    sorted(reached)
)

print(
    "Tempi di adozione:",
    adoption_times
)


# --------------------------------------------------
# 3. OSSERVAZIONE PARZIALE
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
print("======================================")
print("       OSSERVAZIONI PARZIALI")
print("======================================")
print()

print(
    "Nodi osservati:",
    observed_nodes
)

print(
    "Tempi osservati:",
    observed_times
)


# --------------------------------------------------
# 4. CONTROLLO
# --------------------------------------------------

if len(observed_nodes) < 2:

    print()
    print(
        "Numero di observer insufficiente "
        "per effettuare la detection."
    )

    exit()


# --------------------------------------------------
# 5. SOURCE DETECTOR
# --------------------------------------------------

detector = SourceDetector(G)


# --------------------------------------------------
# METODO TOPOLOGICO
# --------------------------------------------------

estimated_topological, ranking_topological = (
    detector.estimate_source_closeness(
        observed_nodes
    )
)


topological_distance = (
    detector.distance_from_true_source(
        source,
        estimated_topological
    )
)


# --------------------------------------------------
# METODO TEMPORALE
# --------------------------------------------------

estimated_temporal, ranking_temporal = (
    detector.estimate_source_temporal(
        observed_nodes,
        observed_times
    )
)


temporal_distance = (
    detector.distance_from_true_source(
        source,
        estimated_temporal
    )
)


# --------------------------------------------------
# 6. RISULTATI
# --------------------------------------------------

print()
print("======================================")
print("         SOURCE DETECTION")
print("======================================")
print()

print(
    "Sorgente reale:",
    source
)


print()
print("----- METODO TOPOLOGICO -----")

print(
    "Sorgente stimata:",
    estimated_topological
)

print(
    "Distanza dalla sorgente reale:",
    topological_distance
)

print(
    "Corretto:",
    estimated_topological == source
)


print()
print("----- METODO TEMPORALE -----")

print(
    "Sorgente stimata:",
    estimated_temporal
)

print(
    "Distanza dalla sorgente reale:",
    temporal_distance
)

print(
    "Corretto:",
    estimated_temporal == source
)


# --------------------------------------------------
# 7. RANKING TEMPORALE
# --------------------------------------------------

print()
print("Ranking temporale:")
print()


for position, (
    candidate,
    error
) in enumerate(
    ranking_temporal,
    start=1
):

    print(
        position,
        "-",
        candidate,
        "| errore medio:",
        round(error, 3)
    )