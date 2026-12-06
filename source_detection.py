import networkx as nx
from statistics import median

from simulation import run_simulation


class SourceDetector:

    def __init__(self, graph):
        self.graph = graph


    # --------------------------------------------------
    # METODO 1:
    # BASELINE TOPOLOGICA
    # --------------------------------------------------

    def estimate_source_closeness(
        self,
        observed_nodes
    ):

        ranking = []

        for candidate in self.graph.nodes():

            distances = []

            for observer in observed_nodes:

                try:

                    distance = nx.shortest_path_length(
                        self.graph,
                        source=candidate,
                        target=observer
                    )

                    distances.append(distance)

                except nx.NetworkXNoPath:
                    pass


            if len(distances) == 0:

                score = 0

            else:

                mean_distance = (
                    sum(distances)
                    / len(distances)
                )

                score = 1 / (
                    1 + mean_distance
                )


            ranking.append(
                (
                    candidate,
                    score
                )
            )


        ranking.sort(
            key=lambda item: (
                -item[1],
                item[0]
            )
        )

        estimated_source = ranking[0][0]

        return estimated_source, ranking


    # --------------------------------------------------
    # METODO 2:
    # TEMPORALE V1
    # Assume t0 = 0
    # --------------------------------------------------

    def estimate_source_temporal(
        self,
        observed_nodes,
        observed_times
    ):

        scored_candidates = []


        for candidate in self.graph.nodes():

            errors = []
            distances = []


            for node in observed_nodes:

                observed_step = observed_times[node]

                try:

                    distance = nx.shortest_path_length(
                        self.graph,
                        source=candidate,
                        target=node
                    )

                except nx.NetworkXNoPath:
                    continue


                error = abs(
                    observed_step
                    - distance
                )

                errors.append(error)
                distances.append(distance)


            if errors:

                mean_error = (
                    sum(errors)
                    / len(errors)
                )

                mean_distance = (
                    sum(distances)
                    / len(distances)
                )

            else:

                mean_error = float("inf")
                mean_distance = float("inf")


            scored_candidates.append(
                (
                    candidate,
                    mean_error,
                    mean_distance
                )
            )


        scored_candidates.sort(
            key=lambda item: (
                item[1],
                item[2],
                item[0]
            )
        )


        ranking = [
            (
                candidate,
                error
            )
            for candidate, error, _
            in scored_candidates
        ]


        estimated_source = ranking[0][0]

        return estimated_source, ranking


    # --------------------------------------------------
    # METODO 3:
    # SIMULATION-BASED SOURCE DETECTION
    # --------------------------------------------------

    def estimate_source_simulation_based(
        self,
        observed_nodes,
        observed_times,
        simulations_per_candidate=50,
        base_seed=5000,
        missing_penalty=5.0
    ):

        ranking = []


        # --------------------------------------------------
        # PROVIAMO OGNI NODO COME POSSIBILE SORGENTE
        # --------------------------------------------------

        for candidate in self.graph.nodes():

            simulation_scores = []

            complete_matches = 0


            # --------------------------------------------------
            # MOLTE SIMULAZIONI PER IL CANDIDATO
            # --------------------------------------------------

            for simulation_index in range(
                simulations_per_candidate
            ):

                simulation_seed = (
                    base_seed
                    + simulation_index
                )


                simulated = run_simulation(
                    seed=simulation_seed,
                    source=candidate
                )


                simulated_times = (
                    simulated["adoption_times"]
                )


                matched_observations = []

                missing_observers = 0


                # ------------------------------------------
                # CONFRONTO CON GLI OSSERVATORI REALI
                # ------------------------------------------

                for node in observed_nodes:

                    if node in simulated_times:

                        matched_observations.append(
                            (
                                observed_times[node],
                                simulated_times[node]
                            )
                        )

                    else:

                        missing_observers += 1


                # ------------------------------------------
                # TUTTI GLI OSSERVATORI SONO COMPARSI
                # ------------------------------------------

                if missing_observers == 0:

                    complete_matches += 1


                # ------------------------------------------
                # CONFRONTO TEMPORALE
                # ------------------------------------------
                #
                # Non imponiamo che la cascata reale
                # inizi esattamente allo stesso istante.
                #
                # Calcoliamo quindi uno shift temporale.
                # ------------------------------------------

                if matched_observations:

                    offsets = [
                        observed_time
                        - simulated_time
                        for (
                            observed_time,
                            simulated_time
                        ) in matched_observations
                    ]


                    time_shift = median(
                        offsets
                    )


                    timing_errors = []


                    for (
                        observed_time,
                        simulated_time
                    ) in matched_observations:

                        aligned_simulated_time = (
                            simulated_time
                            + time_shift
                        )


                        error = abs(
                            observed_time
                            - aligned_simulated_time
                        )


                        timing_errors.append(error)


                    mean_timing_error = (
                        sum(timing_errors)
                        / len(timing_errors)
                    )

                else:

                    mean_timing_error = 0


                # ------------------------------------------
                # PENALITÀ PER OSSERVATORI NON RIPRODOTTI
                # ------------------------------------------

                simulation_score = (
                    mean_timing_error
                    +
                    missing_observers
                    * missing_penalty
                )


                simulation_scores.append(
                    simulation_score
                )


            # --------------------------------------------------
            # SCORE MEDIO DEL CANDIDATO
            # --------------------------------------------------

            mean_score = (
                sum(simulation_scores)
                / len(simulation_scores)
            )


            complete_match_rate = (
                complete_matches
                / simulations_per_candidate
            )


            ranking.append(
                (
                    candidate,
                    mean_score,
                    complete_match_rate
                )
            )


        # --------------------------------------------------
        # RANKING FINALE
        # --------------------------------------------------
        #
        # Vince:
        #
        # 1. score medio più basso
        # 2. percentuale di match completi più alta
        # 3. nome agente per parità
        # --------------------------------------------------

        ranking.sort(
            key=lambda item: (
                item[1],
                -item[2],
                item[0]
            )
        )


        estimated_source = ranking[0][0]

        return estimated_source, ranking


    # --------------------------------------------------
    # DISTANZA DALLA SORGENTE REALE
    # --------------------------------------------------

    def distance_from_true_source(
        self,
        true_source,
        estimated_source
    ):

        return nx.shortest_path_length(
            self.graph,
            source=true_source,
            target=estimated_source
        )