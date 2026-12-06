import pandas as pd


# --------------------------------------------------
# 1. CARICAMENTO RISULTATI PRECEDENTI
# --------------------------------------------------

df = pd.read_csv(
    "observation_rate_results.csv"
)


# Trasformiamo 0.30, 0.50, 0.70
# in 30, 50, 70 per comodità

df["rate_percentage"] = (
    df["requested_rate"]
    * 100
).round().astype(int)


REQUIRED_RATES = {
    30,
    50,
    70
}


# --------------------------------------------------
# 2. IDENTIFICAZIONE DEI CASI PAIRED
# --------------------------------------------------
#
# Un caso è identificato da:
#
# - sorgente reale
# - run
# - seed della cascata
#
# Lo teniamo SOLO se è valido
# a 30%, 50% e 70%.
# --------------------------------------------------

paired_keys = []


grouped = df.groupby(
    [
        "true_source",
        "run",
        "real_seed"
    ]
)


for key, group in grouped:

    valid_group = group[
        group["valid_detection"] == True
    ]

    valid_rates = set(
        valid_group[
            "rate_percentage"
        ].tolist()
    )


    if REQUIRED_RATES.issubset(
        valid_rates
    ):

        paired_keys.append(
            key
        )


# --------------------------------------------------
# 3. CREAZIONE DATAFRAME PAIRED
# --------------------------------------------------

paired_rows = []


for (
    true_source,
    run,
    real_seed
) in paired_keys:

    case_rows = df[
        (df["true_source"] == true_source)
        &
        (df["run"] == run)
        &
        (df["real_seed"] == real_seed)
    ]


    case_rows = case_rows[
        case_rows[
            "rate_percentage"
        ].isin(
            REQUIRED_RATES
        )
    ]


    paired_rows.append(
        case_rows
    )


if paired_rows:

    paired_df = pd.concat(
        paired_rows,
        ignore_index=True
    )

else:

    paired_df = pd.DataFrame()


# --------------------------------------------------
# 4. SALVATAGGIO CASI PAIRED
# --------------------------------------------------

paired_df.to_csv(
    "paired_observation_results.csv",
    index=False
)


# --------------------------------------------------
# 5. FUNZIONE PER CALCOLARE LE METRICHE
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
# 6. METRICHE PER 30%, 50%, 70%
# --------------------------------------------------

summary = []


for rate in [
    30,
    50,
    70
]:

    rate_df = paired_df[
        paired_df[
            "rate_percentage"
        ] == rate
    ]


    topological = (
        calculate_metrics(
            rate_df,
            "topological"
        )
    )


    temporal = (
        calculate_metrics(
            rate_df,
            "temporal"
        )
    )


    if len(rate_df) > 0:

        realized_rate = (
            rate_df[
                "realized_rate"
            ].mean()
            * 100
        )

    else:

        realized_rate = 0


    summary.append({

        "rate":
            rate,

        "paired_cases":
            len(rate_df),

        "mean_realized_rate":
            round(
                realized_rate,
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
    "paired_observation_summary.csv",
    index=False
)


# --------------------------------------------------
# 7. STAMPA RISULTATI
# --------------------------------------------------

number_of_paired_cases = len(
    paired_keys
)


print()
print("======================================")
print("       PAIRED COMPARISON")
print("======================================")
print()

print(
    "Casi validi a tutte le percentuali:",
    number_of_paired_cases
)

print()


for row in summary:

    print(
        "OBSERVATION RATE:",
        row["rate"],
        "%"
    )

    print(
        "Percentuale effettiva media:",
        row[
            "mean_realized_rate"
        ],
        "%"
    )

    print()

    print("  TOPOLOGICO")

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

    print("  TEMPORALE")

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


# --------------------------------------------------
# 8. MIGLIORAMENTO DEL TEMPORALE
# --------------------------------------------------

if len(summary) == 3:

    temporal_30 = summary[0]
    temporal_50 = summary[1]
    temporal_70 = summary[2]


    improvement_30_50 = (
        temporal_50[
            "temporal_accuracy"
        ]
        -
        temporal_30[
            "temporal_accuracy"
        ]
    )


    improvement_50_70 = (
        temporal_70[
            "temporal_accuracy"
        ]
        -
        temporal_50[
            "temporal_accuracy"
        ]
    )


    improvement_30_70 = (
        temporal_70[
            "temporal_accuracy"
        ]
        -
        temporal_30[
            "temporal_accuracy"
        ]
    )


    print(
        "======================================"
    )

    print(
        " MIGLIORAMENTO TEMPORALE"
    )

    print(
        "======================================"
    )

    print()

    print(
        "30% -> 50%:",
        round(
            improvement_30_50,
            2
        ),
        "punti percentuali"
    )

    print(
        "50% -> 70%:",
        round(
            improvement_50_70,
            2
        ),
        "punti percentuali"
    )

    print(
        "30% -> 70%:",
        round(
            improvement_30_70,
            2
        ),
        "punti percentuali"
    )


print()
print(
    "File paired_observation_results.csv salvato."
)

print(
    "File paired_observation_summary.csv salvato."
)