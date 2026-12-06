import pandas as pd

from simulation import run_simulation
from source_detection import SourceDetector
from observation import ObserverModel


# --------------------------------------------------
# CONFIGURAZIONE
# --------------------------------------------------

RUNS_PER_SOURCE = 10

OBSERVATION_RATES = [
    0.30,
    0.50,
    0.70
]

SOURCES = [
    f"A{i}"
    for i in range(10)
]


results = []


# --------------------------------------------------
# FUNZIONE PER TROVARE IL RANK
# DELLA SORGENTE REALE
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
    print("SORGENTE:", source)
    print("======================================")


    for run_index in range(
        RUNS_PER_SOURCE
    ):

        # --------------------------------------------------
        # 1. GENERAZIONE DELLA CASCATA REALE
        # --------------------------------------------------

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


        # --------------------------------------------------
        # NUMERO DI NODI OSSERVABILI
        # --------------------------------------------------

        eligible_nodes = [

            node

            for node in reached

            if (
                node in adoption_times
                and node != source
            )
        ]


        eligible_count = len(
            eligible_nodes
        )


        # --------------------------------------------------
        # 2. PROVIAMO 30%, 50%, 70%
        # --------------------------------------------------

        for observation_rate in (
            OBSERVATION_RATES
        ):

            observer_model = ObserverModel(
                observation_rate=
                    observation_rate,
                exclude_source=True
            )


            # Lo stesso seed viene usato per
            # tutte le percentuali dello stesso caso.
            #
            # Questo permette di avere observer
            # progressivamente inclusivi.

            observation_seed = (
                20000
                + source_index * 100
                + run_index
            )


            (
                observed_nodes,
                observed_times
            ) = (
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


            # Percentuale realmente osservata

            if eligible_count > 0:

                realized_rate = (
                    observer_count
                    / eligible_count
                )

            else:

                realized_rate = 0


            print(
                "Run",
                run_index + 1,
                "| rate:",
                int(
                    observation_rate * 100
                ),
                "%",
                "| cascata:",
                cascade_size,
                "| osservabili:",
                eligible_count,
                "| observer:",
                observer_count
            )


            # --------------------------------------------------
            # 3. CASO NON VALIDO
            # --------------------------------------------------

            if observer_count < 2:

                results.append({

                    "true_source":
                        source,

                    "run":
                        run_index + 1,

                    "real_seed":
                        real_seed,

                    "requested_rate":
                        observation_rate,

                    "realized_rate":
                        realized_rate,

                    "cascade_size":
                        cascade_size,

                    "eligible_nodes":
                        eligible_count,

                    "observer_count":
                        observer_count,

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
                        None
                })


                continue


            # --------------------------------------------------
            # 4. SOURCE DETECTOR
            # --------------------------------------------------

            detector = SourceDetector(
                G
            )


            # ==================================================
            # METODO 1:
            # BASELINE TOPOLOGICA
            # ==================================================

            (
                estimated_topological,
                ranking_topological
            ) = (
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


            topological_rank = find_rank(
                ranking_topological,
                source
            )


            # ==================================================
            # METODO 2:
            # TEMPORALE
            # ==================================================

            (
                estimated_temporal,
                ranking_temporal
            ) = (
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


            temporal_rank = find_rank(
                ranking_temporal,
                source
            )


            # --------------------------------------------------
            # 5. SALVATAGGIO
            # --------------------------------------------------

            results.append({

                "true_source":
                    source,

                "run":
                    run_index + 1,

                "real_seed":
                    real_seed,

                "requested_rate":
                    observation_rate,

                "realized_rate":
                    realized_rate,

                "cascade_size":
                    cascade_size,

                "eligible_nodes":
                    eligible_count,

                "observer_count":
                    observer_count,

                "valid_detection":
                    True,

                # TOPOLOGICO

                "topological_source":
                    estimated_topological,

                "topological_correct":
                    (
                        estimated_topological
                        == source
                    ),

                "topological_distance":
                    topological_distance,

                "topological_rank":
                    topological_rank,

                # TEMPORALE

                "temporal_source":
                    estimated_temporal,

                "temporal_correct":
                    (
                        estimated_temporal
                        == source
                    ),

                "temporal_distance":
                    temporal_distance,

                "temporal_rank":
                    temporal_rank
            })


# --------------------------------------------------
# 6. DATAFRAME COMPLETO
# --------------------------------------------------

df = pd.DataFrame(
    results
)


df.to_csv(
    "observation_rate_results.csv",
    index=False
)


# --------------------------------------------------
# 7. FUNZIONE METRICHE
# --------------------------------------------------

def calculate_metrics(
    dataframe,
    prefix
):

    if len(dataframe) == 0:

        return {

            "accuracy": 0,

            "top3_accuracy": 0,

            "mean_distance": 0,

            "mean_rank": 0
        }


    accuracy = (

        dataframe[
            f"{prefix}_correct"
        ].mean()

        * 100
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


    return {

        "accuracy":
            round(
                accuracy,
                2
            ),

        "top3_accuracy":
            round(
                top3_accuracy,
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
            )
    }


# --------------------------------------------------
# 8. RIEPILOGO PER OBSERVATION RATE
# --------------------------------------------------

summary = []


for observation_rate in (
    OBSERVATION_RATES
):

    rate_df = df[

        df["requested_rate"]
        == observation_rate

    ]


    valid_df = rate_df[

        rate_df["valid_detection"]
        == True

    ].copy()


    topological = (
        calculate_metrics(
            valid_df,
            "topological"
        )
    )


    temporal = (
        calculate_metrics(
            valid_df,
            "temporal"
        )
    )


    if len(rate_df) > 0:

        mean_realized_rate = (

            rate_df[
                "realized_rate"
            ].mean()

            * 100
        )

    else:

        mean_realized_rate = 0


    summary.append({

        "requested_rate":
            observation_rate,

        "requested_percentage":
            int(
                observation_rate
                * 100
            ),

        "total_cases":
            len(rate_df),

        "valid_cases":
            len(valid_df),

        "excluded_cases":
            (
                len(rate_df)
                - len(valid_df)
            ),

        "mean_realized_percentage":
            round(
                mean_realized_rate,
                2
            ),

        # TOPOLOGICO

        "topological_accuracy":
            topological[
                "accuracy"
            ],

        "topological_top3":
            topological[
                "top3_accuracy"
            ],

        "topological_distance":
            topological[
                "mean_distance"
            ],

        "topological_rank":
            topological[
                "mean_rank"
            ],

        # TEMPORALE

        "temporal_accuracy":
            temporal[
                "accuracy"
            ],

        "temporal_top3":
            temporal[
                "top3_accuracy"
            ],

        "temporal_distance":
            temporal[
                "mean_distance"
            ],

        "temporal_rank":
            temporal[
                "mean_rank"
            ]
    })


summary_df = pd.DataFrame(
    summary
)


summary_df.to_csv(
    "observation_rate_summary.csv",
    index=False
)


# --------------------------------------------------
# 9. STAMPA RISULTATI
# --------------------------------------------------

print()
print()
print("======================================")
print("     CONFRONTO OBSERVATION RATE")
print("======================================")
print()


for row in summary:

    print(
        "OBSERVATION RATE:",
        row[
            "requested_percentage"
        ],
        "%"
    )


    print(
        "Casi validi:",
        row["valid_cases"],
        "/",
        row["total_cases"]
    )


    print(
        "Percentuale effettiva media:",
        row[
            "mean_realized_percentage"
        ],
        "%"
    )


    print()

    print(
        "  TOPOLOGICO"
    )

    print(
        "  Accuracy:",
        row[
            "topological_accuracy"
        ],
        "%"
    )

    print(
        "  Top-3:",
        row[
            "topological_top3"
        ],
        "%"
    )

    print(
        "  Distanza media:",
        row[
            "topological_distance"
        ]
    )

    print(
        "  Ranking medio:",
        row[
            "topological_rank"
        ]
    )


    print()

    print(
        "  TEMPORALE"
    )

    print(
        "  Accuracy:",
        row[
            "temporal_accuracy"
        ],
        "%"
    )

    print(
        "  Top-3:",
        row[
            "temporal_top3"
        ],
        "%"
    )

    print(
        "  Distanza media:",
        row[
            "temporal_distance"
        ]
    )

    print(
        "  Ranking medio:",
        row[
            "temporal_rank"
        ]
    )


    print()
    print("--------------------------------------")
    print()


print(
    "File observation_rate_results.csv salvato."
)

print(
    "File observation_rate_summary.csv salvato."
)