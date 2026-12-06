import pandas as pd

from llm_simulation import run_llm_simulation


# --------------------------------------------------
# ESECUZIONE
# --------------------------------------------------

simulation = run_llm_simulation(
    source="A3",
    verbose=True
)


# --------------------------------------------------
# RISULTATI
# --------------------------------------------------

print()
print()
print("======================================")
print("       SIMULAZIONE LLM COMPLETA")
print("======================================")
print()


print(
    "Sorgente:",
    simulation["source"]
)


print(
    "Modello:",
    simulation["model"]
)


print(
    "Agenti raggiunti:",
    len(
        simulation["reached"]
    ),
    "/",
    simulation[
        "graph"
    ].number_of_nodes()
)


print(
    "Nodi raggiunti:",
    sorted(
        simulation["reached"]
    )
)


print(
    "Tempi di adozione:",
    simulation[
        "adoption_times"
    ]
)


# --------------------------------------------------
# SALVATAGGIO CSV
# --------------------------------------------------

df = pd.DataFrame(
    simulation[
        "propagation_log"
    ]
)


df.to_csv(
    "llm_simulation_log.csv",
    index=False
)


print()
print(
    "File llm_simulation_log.csv salvato."
)