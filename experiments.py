import pandas as pd

from simulation import run_simulation
from source_detection import SourceDetector
from observation import ObserverModel


# --------------------------------------------------
# CONFIGURAZIONE ESPERIMENTO
# --------------------------------------------------

RUNS_PER_SOURCE = 10

OBSERVATION_RATE = 0.50

SIMULATIONS_PER_CANDIDATE = 30

MISSING_PENALTY = 5.0

SOURCES = [
    f"A{i}"
    for i in range(10)
]


results = []


# --------------------------------------------------
# FUNZIONE PER TROVARE LA POSIZIONE
# DELLA SORGENTE REALE NEL RANKING
# --------------------------------------------------

def find_rank(
    ranking,
    true_source
):

    for position, item in enumerate(
        ranking,
        start=1
    ):

        if item[0] == true_source:
            return position

    return None


# --------------------------------------------------
# ESPERIMENTI
# --------------------------------------------------

for source_index, source in enumerate(SOURCES):

    print()
    print("======================================")
    print("SORGENTE REALE:", source)
    print("======================================")


    for run_index in range(RUNS_PER_SOURCE):

        # ----------------------------------------------
        # 1. GENERAZIONE DELLA CASCATA REALE
        # ----------------------------------------------

        real_seed = (
            source_index * 100
            + run_index
        )


        simulation = run_simulation(
            seed=real_seed,
            source=source
        )


        G = simulation["graph"]

        reached = simulation["reached"]

        adoption_times = (
            simulation["adoption_times"]
        )


        cascade_size = len(reached)


        # ----------------------------------------------
        # 2. SELEZIONE DEGLI OBSERVER
        # ----------------------------------------------

        observer_model = ObserverModel(
            observation_rate=OBSERVATION_RATE,
            exclude_source=True
        )


        observation_seed = (
            20000
            + source_index * 100
            + run_index
        )


        observed_nodes, observed_times = (
            observer_model.select_observers(
                reached_nodes=reached,
                adoption_times=adoption_times,
                source=source,
                seed=observation_seed
            )
        )


        observer_count = len(
            observed_nodes
        )


        print(
            "Run",
            run_index + 1,
            "/",
            RUNS_PER_SOURCE,
            "| cascata:",
            cascade_size,
            "| observer:",
            observer_count
        )


        # ----------------------------------------------
        # 3. CASO NON VALIDO
        # ----------------------------------------------

        if observer_count < 2:

            results.append({

                "true_source":
                    source,

                "run":
                    run_index + 1,

                "real_seed":
                    real_seed,

                "cascade_size":
                    cascade_size,

                "observer_count":
                    observer_count,

                "observation_rate":
                    OBSERVATION_RATE,

                "valid_detection":
                    False,

                "topological_source":
                    None,

                "topological_correct":
                    None,

                "topological_distance":
                    None,

                "topological_rank":
                    None,

                "temporal_source":
                    None,

                "temporal_correct":
                    None,

                "temporal_distance":
                    None,

                "temporal_rank":
                    None,

                "simulation_source":
                    None,

                "simulation_correct":
                    None,

                "simulation_distance":
                    None,

                "simulation_rank":
                    None

            })

            continue


        # ----------------------------------------------
        # 4. SOURCE DETECTOR
        # ----------------------------------------------

        detector = SourceDetector(G)


        # ==============================================
        # METODO 1:
        # BASELINE TOPOLOGICA
        # ==============================================

        (
            estimated_topological,
            ranking_topological
        ) = detector.estimate_source_closeness(
            observed_nodes
        )


        topological_distance = (
            detector.distance_from_true_source(
                source,
                estimated_topological
            )
        )


        topological_rank = find_rank(
            ranking_topological,
            source
        )


        # ==============================================
        # METODO 2:
        # TEMPORALE
        # ==============================================

        (
            estimated_temporal,
            ranking_temporal
        ) = detector.estimate_source_temporal(
            observed_nodes,
            observed_times
        )


        temporal_distance = (
            detector.distance_from_true_source(
                source,
                estimated_temporal
            )
        )


        temporal_rank = find_rank(
            ranking_temporal,
            source
        )


        # ==============================================
        # METODO 3:
        # SIMULATION-BASED
        # ==============================================

        detection_seed = (
            50000
            + source_index * 1000
            + run_index * 100
        )


        (
            estimated_simulation,
            ranking_simulation
        ) = (
            detector.estimate_source_simulation_based(
                observed_nodes,
                observed_times,
                simulations_per_candidate=
                    SIMULATIONS_PER_CANDIDATE,
                base_seed=detection_seed,
                missing_penalty=
                    MISSING_PENALTY
            )
        )


        simulation_distance = (
            detector.distance_from_true_source(
                source,
                estimated_simulation
            )
        )


        simulation_rank = find_rank(
            ranking_simulation,
            source
        )


        # ----------------------------------------------
        # 5. SALVATAGGIO DEL RISULTATO
        # ----------------------------------------------

        results.append({

            "true_source":
                source,

            "run":
                run_index + 1,

            "real_seed":
                real_seed,

            "cascade_size":
                cascade_size,

            "observer_count":
                observer_count,

            "observation_rate":
                OBSERVATION_RATE,

            "valid_detection":
                True,

            # METODO 1

            "topological_source":
                estimated_topological,

            "topological_correct":
                estimated_topological == source,

            "topological_distance":
                topological_distance,

            "topological_rank":
                topological_rank,

            # METODO 2

            "temporal_source":
                estimated_temporal,

            "temporal_correct":
                estimated_temporal == source,

            "temporal_distance":
                temporal_distance,

            "temporal_rank":
                temporal_rank,

            # METODO 3

            "simulation_source":
                estimated_simulation,

            "simulation_correct":
                estimated_simulation == source,

            "simulation_distance":
                simulation_distance,

            "simulation_rank":
                simulation_rank

        })


# --------------------------------------------------
# 6. DATAFRAME COMPLETO
# --------------------------------------------------

df = pd.DataFrame(
    results
)


df.to_csv(
    "observer_experiments_results.csv",
    index=False
)


valid_df = df[
    df["valid_detection"] == True
].copy()


# --------------------------------------------------
# 7. FUNZIONE PER CALCOLARE LE METRICHE
# --------------------------------------------------

def calculate_metrics(
    dataframe,
    prefix
):

    if len(dataframe) == 0:

        return {
            "accuracy": 0,
            "mean_distance": 0,
            "mean_rank": 0,
            "top3_accuracy": 0
        }


    accuracy = (
        dataframe[
            f"{prefix}_correct"
        ].mean()
        * 100
    )


    mean_distance = (
        dataframe[
            f"{prefix}_distance"
        ].mean()
    )


    mean_rank = (
        dataframe[
            f"{prefix}_rank"
        ].mean()
    )


    top3_accuracy = (
        (
            dataframe[
                f"{prefix}_rank"
            ]
            <= 3
        ).mean()
        * 100
    )


    return {

        "accuracy":
            round(
                accuracy,
                2
            ),

        "mean_distance":
            round(
                mean_distance,
                3
            ),

        "mean_rank":
            round(
                mean_rank,
                3
            ),

        "top3_accuracy":
            round(
                top3_accuracy,
                2
            )
    }


# --------------------------------------------------
# 8. RISULTATI GLOBALI
# --------------------------------------------------

topological_metrics = (
    calculate_metrics(
        valid_df,
        "topological"
    )
)


temporal_metrics = (
    calculate_metrics(
        valid_df,
        "temporal"
    )
)


simulation_metrics = (
    calculate_metrics(
        valid_df,
        "simulation"
    )
)


# --------------------------------------------------
# 9. RIEPILOGO PER SORGENTE
# --------------------------------------------------

summary = []


for source in SOURCES:

    source_df = valid_df[
        valid_df["true_source"] == source
    ]


    topological = calculate_metrics(
        source_df,
        "topological"
    )


    temporal = calculate_metrics(
        source_df,
        "temporal"
    )


    simulation_based = calculate_metrics(
        source_df,
        "simulation"
    )


    summary.append({

        "source":
            source,

        "valid_runs":
            len(source_df),

        "topological_accuracy":
            topological["accuracy"],

        "temporal_accuracy":
            temporal["accuracy"],

        "simulation_accuracy":
            simulation_based["accuracy"],

        "topological_mean_distance":
            topological["mean_distance"],

        "temporal_mean_distance":
            temporal["mean_distance"],

        "simulation_mean_distance":
            simulation_based["mean_distance"],

        "topological_mean_rank":
            topological["mean_rank"],

        "temporal_mean_rank":
            temporal["mean_rank"],

        "simulation_mean_rank":
            simulation_based["mean_rank"]

    })


summary_df = pd.DataFrame(
    summary
)


summary_df.to_csv(
    "observer_experiments_summary.csv",
    index=False
)


# --------------------------------------------------
# 10. STAMPA RISULTATI PER SORGENTE
# --------------------------------------------------

print()
print()
print("======================================")
print("       RISULTATI PER SORGENTE")
print("======================================")
print()


for row in summary:

    print(
        row["source"],
        "| valide:",
        row["valid_runs"],
        "/",
        RUNS_PER_SOURCE
    )


    print(
        "  Topologico:",
        row[
            "topological_accuracy"
        ],
        "%"
    )


    print(
        "  Temporale:",
        row[
            "temporal_accuracy"
        ],
        "%"
    )


    print(
        "  Simulation-based:",
        row[
            "simulation_accuracy"
        ],
        "%"
    )


    print()


# --------------------------------------------------
# 11. STAMPA RISULTATI GLOBALI
# --------------------------------------------------

total_cases = (
    len(SOURCES)
    * RUNS_PER_SOURCE
)


print()
print("======================================")
print("          RISULTATI GLOBALI")
print("======================================")
print()


print(
    "Casi totali:",
    total_cases
)


print(
    "Casi validi:",
    len(valid_df)
)


print(
    "Casi esclusi:",
    total_cases
    - len(valid_df)
)


print(
    "Observation rate:",
    int(
        OBSERVATION_RATE * 100
    ),
    "%"
)


print()


print("----- METODO 1: TOPOLOGICO -----")

print(
    "Accuracy:",
    topological_metrics["accuracy"],
    "%"
)

print(
    "Top-3 Accuracy:",
    topological_metrics["top3_accuracy"],
    "%"
)

print(
    "Distanza media:",
    topological_metrics["mean_distance"]
)

print(
    "Ranking medio:",
    topological_metrics["mean_rank"]
)


print()


print("----- METODO 2: TEMPORALE -----")

print(
    "Accuracy:",
    temporal_metrics["accuracy"],
    "%"
)

print(
    "Top-3 Accuracy:",
    temporal_metrics["top3_accuracy"],
    "%"
)

print(
    "Distanza media:",
    temporal_metrics["mean_distance"]
)

print(
    "Ranking medio:",
    temporal_metrics["mean_rank"]
)


print()


print("----- METODO 3: SIMULATION-BASED -----")

print(
    "Accuracy:",
    simulation_metrics["accuracy"],
    "%"
)

print(
    "Top-3 Accuracy:",
    simulation_metrics["top3_accuracy"],
    "%"
)

print(
    "Distanza media:",
    simulation_metrics["mean_distance"]
)

print(
    "Ranking medio:",
    simulation_metrics["mean_rank"]
)


print()
print(
    "File observer_experiments_results.csv salvato."
)

print(
    "File observer_experiments_summary.csv salvato."
)