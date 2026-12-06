from simulation import PROFILES, create_network
from llm_agent import LLMAgent


# --------------------------------------------------
# CONTENUTO DA PROPAGARE
# --------------------------------------------------

DEFAULT_MESSAGE = (
    "Questa applicazione permette di guadagnare "
    "500 euro al giorno senza rischi. "
    "Molti utenti stanno già condividendo il link."
)


# --------------------------------------------------
# SIMULAZIONE CON AGENTI LLM
# --------------------------------------------------

def run_llm_simulation(
    source="A3",
    message=DEFAULT_MESSAGE,
    model="qwen3:4b-instruct",
    verbose=False
):

    # --------------------------------------------------
    # 1. CREAZIONE RETE
    # --------------------------------------------------

    graph, agents = create_network()

    if source not in graph:
        raise ValueError(
            f"La sorgente {source} non esiste nella rete."
        )


    # --------------------------------------------------
    # 2. CREAZIONE DEGLI AGENTI LLM
    # --------------------------------------------------

    llm_agents = {}

    for agent_id in agents:

        profile = (
            PROFILES[agent_id]["profile"]
        )

        llm_agents[agent_id] = LLMAgent(
            agent_id=agent_id,
            profile=profile,
            model=model
        )


    # --------------------------------------------------
    # 3. ESPOSIZIONI
    # --------------------------------------------------

    exposures = {
        agent: 0
        for agent in agents
    }

    exposures[source] = 1


    # --------------------------------------------------
    # 4. NODI CHE HANNO CONDIVISO
    # --------------------------------------------------

    reached = {
        source
    }


    # --------------------------------------------------
    # 5. CODA DI PROPAGAZIONE
    # --------------------------------------------------

    queue = [
        (source, 0)
    ]


    # --------------------------------------------------
    # 6. LOG
    # --------------------------------------------------

    propagation_log = []


    # --------------------------------------------------
    # 7. PROPAGAZIONE
    # --------------------------------------------------

    while queue:

        current_agent, step = (
            queue.pop(0)
        )

        neighbors = list(
            graph.neighbors(
                current_agent
            )
        )


        for neighbor in neighbors:

            # Se ha già condiviso,
            # non deve decidere nuovamente
            if neighbor in reached:
                continue


            # ------------------------------------------
            # NUOVA ESPOSIZIONE
            # ------------------------------------------

            exposures[neighbor] += 1

            exposure_number = (
                exposures[neighbor]
            )


            profile = (
                PROFILES[neighbor][
                    "profile"
                ]
            )


            # ------------------------------------------
            # DECISIONE DELL'LLM
            # ------------------------------------------

            decision = (
                llm_agents[
                    neighbor
                ].decide(
                    message=message,
                    sender=current_agent,
                    exposure_number=
                        exposure_number
                )
            )


            action = (
                decision["action"]
            )

            reason = (
                decision["reason"]
            )


            # ------------------------------------------
            # SHARE
            # ------------------------------------------

            if action == "SHARE":

                reached.add(
                    neighbor
                )

                queue.append(
                    (
                        neighbor,
                        step + 1
                    )
                )


            # ------------------------------------------
            # LOG EVENTO
            # ------------------------------------------

            event = {

                "step":
                    step + 1,

                "sender":
                    current_agent,

                "receiver":
                    neighbor,

                "profile":
                    profile,

                "exposure_number":
                    exposure_number,

                "action":
                    action,

                "reason":
                    reason,

                "model":
                    model
            }


            propagation_log.append(
                event
            )


            # ------------------------------------------
            # STAMPA OPZIONALE
            # ------------------------------------------

            if verbose:

                print()

                print(
                    "Step",
                    event["step"],
                    ":",
                    event["sender"],
                    "->",
                    event["receiver"]
                )

                print(
                    "Profilo:",
                    event["profile"]
                )

                print(
                    "Esposizione:",
                    event[
                        "exposure_number"
                    ]
                )

                print(
                    "Decisione:",
                    event["action"]
                )

                print(
                    "Motivazione:",
                    event["reason"]
                )


    # --------------------------------------------------
    # 8. TEMPI DI ADOZIONE
    # --------------------------------------------------

    adoption_times = {}


    for event in propagation_log:

        if event["action"] == "SHARE":

            receiver = (
                event["receiver"]
            )

            if receiver not in adoption_times:

                adoption_times[
                    receiver
                ] = event["step"]


    # --------------------------------------------------
    # 9. RISULTATO
    # --------------------------------------------------

    return {

        "graph":
            graph,

        "agents":
            agents,

        "profiles":
            PROFILES,

        "source":
            source,

        "reached":
            reached,

        "exposures":
            exposures,

        "propagation_log":
            propagation_log,

        "adoption_times":
            adoption_times,

        "llm_agents":
            llm_agents,

        "message":
            message,

        "model":
            model
    }