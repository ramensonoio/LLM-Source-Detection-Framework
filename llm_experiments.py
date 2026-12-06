import pandas as pd

from llm_simulation import run_llm_simulation
from observation import ObserverModel
from source_detection import SourceDetector


# --------------------------------------------------
# CONFIGURAZIONE
# --------------------------------------------------

SOURCES = [
    f"A{i}"
    for i in range(10)
]

OBSERVATION_RATE = 0.50

OBSERVER_RUNS = 10

EXPERIMENT_MESSAGE = (
    "Sta circolando un avviso secondo cui una popolare "
    "applicazione avrebbe subito un problema di sicurezza. "
    "Alcuni utenti riferiscono accessi anomali e consigliano "
    "di cambiare immediatamente la password. "
    "Non sono ancora disponibili comunicazioni ufficiali."
)

# --------------------------------------------------
# FUNZIONE PER TROVARE IL RANK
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
# RISULTATI
# --------------------------------------------------

results = []

cascade_results = []


# --------------------------------------------------
# ESPERIMENTI
# --------------------------------------------------

for source_index, source in enumerate(
    SOURCES
):

    print()
    print("======================================")
    print("SORGENTE LLM:", source)
    print("======================================")
    print()


    # --------------------------------------------------
    # 1. UNA CASCATA LLM PER QUESTA SORGENTE
    # --------------------------------------------------

    simulation = run_llm_simulation(
    source=source,
    message=EXPERIMENT_MESSAGE,
    verbose=False
)


    G = simulation["graph"]

    reached = simulation["reached"]

    adoption_times = (
        simulation["adoption_times"]
    )

    propagation_log = (
        simulation["propagation_log"]
    )


    cascade_size = len(
        reached
    )


    if adoption_times:

        max_step = max(
            adoption_times.values()
        )

    else:

        max_step = 0


    print(
        "Dimensione cascata:",
        cascade_size,
        "/",
        G.number_of_nodes()
    )

    print(
        "Nodi:",
        sorted(reached)
    )

    print(
        "Profondità:",
        max_step
    )


    # --------------------------------------------------
    # DATI DELLA CASCATA
    # --------------------------------------------------

    cascade_results.append({

        "true_source":
            source,

        "cascade_size":
            cascade_size,

        "coverage":
            cascade_size
            / G.number_of_nodes(),

        "max_step":
            max_step,

        "number_of_events":
            len(propagation_log)
    })


    # --------------------------------------------------
    # 2. RIPETIAMO SOLO LA SELEZIONE DEGLI OBSERVER
    # --------------------------------------------------

    for observer_run in range(
        OBSERVER_RUNS
    ):

        observer_model = ObserverModel(
            observation_rate=
                OBSERVATION_RATE,
            exclude_source=True
        )


        observation_seed = (
            30000
            + source_index * 100
            + observer_run
        )


        observed_nodes, observed_times = (
            observer_model.select_observers(
                reached_nodes=reached,
                adoption_times=
                    adoption_times,
                source=source,
                seed=observation_seed
            )
        )


        observer_count = len(
            observed_nodes
        )


        print(
            "Observer run",
            observer_run + 1,
            "/",
            OBSERVER_RUNS,
            "| observer:",
            observer_count
        )


        # --------------------------------------------------
        # CASO NON VALIDO
        # --------------------------------------------------

        if observer_count < 2:

            results.append({

                "true_source":
                    source,

                "observer_run":
                    observer_run + 1,

                "cascade_size":
                    cascade_size,

                "observer_count":
                    observer_count,

                "valid_detection":
                    False
            })

            continue


        # --------------------------------------------------
        # SOURCE DETECTOR
        # --------------------------------------------------

        detector = SourceDetector(
            G
        )


        # --------------------------------------------------
        # TOPOLOGICO
        # --------------------------------------------------

        (
            estimated_topological,
            ranking_topological
        ) = (
            detector
            .estimate_source_closeness(
                observed_nodes
            )
        )


        topological_distance = (
            detector
            .distance_from_true_source(
                source,
                estimated_topological
            )
        )


        topological_rank = (
            find_rank(
                ranking_topological,
                source
            )
        )


        # --------------------------------------------------
        # TEMPORALE
        # --------------------------------------------------

        (
            estimated_temporal,
            ranking_temporal
        ) = (
            detector
            .estimate_source_temporal(
                observed_nodes,
                observed_times
            )
        )


        temporal_distance = (
            detector
            .distance_from_true_source(
                source,
                estimated_temporal
            )
        )


        temporal_rank = (
            find_rank(
                ranking_temporal,
                source
            )
        )


        # --------------------------------------------------
        # MIGLIORI CANDIDATI A PARI MERITO
        # --------------------------------------------------

        best_temporal_score = (
            ranking_temporal[0][1]
        )


        tied_best_candidates = [

            candidate

            for candidate, score
            in ranking_temporal

            if score
            == best_temporal_score
        ]


        true_source_in_best_tie = (
            source
            in tied_best_candidates
        )


        # --------------------------------------------------
        # SALVATAGGIO
        # --------------------------------------------------

        results.append({

            "true_source":
                source,

            "observer_run":
                observer_run + 1,

            "cascade_size":
                cascade_size,

            "observer_count":
                observer_count,

            "valid_detection":
                True,

            # TOPOLOGICO

            "topological_source":
                estimated_topological,

            "topological_correct":
                estimated_topological
                == source,

            "topological_distance":
                topological_distance,

            "topological_rank":
                topological_rank,

            # TEMPORALE

            "temporal_source":
                estimated_temporal,

            "temporal_correct":
                estimated_temporal
                == source,

            "temporal_distance":
                temporal_distance,

            "temporal_rank":
                temporal_rank,

            "temporal_best_score":
                best_temporal_score,

            "temporal_best_tie_size":
                len(
                    tied_best_candidates
                ),

            "temporal_true_in_best_tie":
                true_source_in_best_tie
        })


# --------------------------------------------------
# DATAFRAME DETECTION
# --------------------------------------------------

df = pd.DataFrame(
    results
)


df.to_csv(
    "llm_experiments_results.csv",
    index=False
)


# --------------------------------------------------
# DATAFRAME CASCATE
# --------------------------------------------------

cascade_df = pd.DataFrame(
    cascade_results
)


cascade_df.to_csv(
    "llm_cascade_summary.csv",
    index=False
)


# --------------------------------------------------
# SOLO CASI VALIDI
# --------------------------------------------------

valid_df = df[
    df["valid_detection"] == True
].copy()


# --------------------------------------------------
# METRICHE
# --------------------------------------------------

if len(valid_df) > 0:

    topological_accuracy = (
        valid_df[
            "topological_correct"
        ].mean()
        * 100
    )


    temporal_accuracy = (
        valid_df[
            "temporal_correct"
        ].mean()
        * 100
    )


    temporal_top3 = (
        (
            valid_df[
                "temporal_rank"
            ] <= 3
        ).mean()
        * 100
    )


    temporal_mean_distance = (
        valid_df[
            "temporal_distance"
        ].mean()
    )


    temporal_mean_rank = (
        valid_df[
            "temporal_rank"
        ].mean()
    )


    tie_aware_accuracy = (
        valid_df[
            "temporal_true_in_best_tie"
        ].mean()
        * 100
    )


else:

    topological_accuracy = 0

    temporal_accuracy = 0

    temporal_top3 = 0

    temporal_mean_distance = 0

    temporal_mean_rank = 0

    tie_aware_accuracy = 0


# --------------------------------------------------
# RISULTATI GLOBALI
# --------------------------------------------------

print()
print()
print("======================================")
print("       RISULTATI LLM GLOBALI")
print("======================================")
print()


print(
    "Casi totali:",
    len(df)
)


print(
    "Casi validi:",
    len(valid_df)
)


print(
    "Casi esclusi:",
    len(df) - len(valid_df)
)


print()

print(
    "Topologico Accuracy:",
    round(
        topological_accuracy,
        2
    ),
    "%"
)


print()

print(
    "Temporale Accuracy:",
    round(
        temporal_accuracy,
        2
    ),
    "%"
)


print(
    "Temporale Top-3:",
    round(
        temporal_top3,
        2
    ),
    "%"
)


print(
    "Temporale distanza media:",
    round(
        temporal_mean_distance,
        3
    )
)


print(
    "Temporale ranking medio:",
    round(
        temporal_mean_rank,
        3
    )
)


print(
    "Sorgente nel gruppo "
    "dei migliori candidati:",
    round(
        tie_aware_accuracy,
        2
    ),
    "%"
)


print()
print(
    "File llm_experiments_results.csv salvato."
)

print(
    "File llm_cascade_summary.csv salvato."
)