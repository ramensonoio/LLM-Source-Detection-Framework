import math
import random


class ObserverModel:

    def __init__(
        self,
        observation_rate=0.50,
        exclude_source=True
    ):

        if not 0 < observation_rate <= 1:
            raise ValueError(
                "observation_rate deve essere tra 0 e 1."
            )

        self.observation_rate = observation_rate
        self.exclude_source = exclude_source


    def select_observers(
        self,
        reached_nodes,
        adoption_times,
        source,
        seed
    ):

        # --------------------------------------------------
        # 1. NODI CHE POSSONO ESSERE OSSERVATI
        # --------------------------------------------------

        candidates = [
            node
            for node in reached_nodes
            if node in adoption_times
        ]


        if self.exclude_source:

            candidates = [
                node
                for node in candidates
                if node != source
            ]


        candidates = sorted(candidates)


        # Nessun nodo osservabile
        if len(candidates) == 0:

            return [], {}


        # --------------------------------------------------
        # 2. NUMERO DI OBSERVER
        # --------------------------------------------------
        #
        # Arrotondamento alla percentuale più vicina.
        #
        # NON forziamo più almeno 2 observer.
        # Se ne risultano 0 o 1, sarà l'esperimento
        # a considerare il caso non valido.
        # --------------------------------------------------

        observer_count = math.floor(
            len(candidates)
            * self.observation_rate
            + 0.5
        )


        if observer_count == 0:

            return [], {}


        observer_count = min(
            observer_count,
            len(candidates)
        )


        # --------------------------------------------------
        # 3. SELEZIONE CASUALE RIPRODUCIBILE
        # --------------------------------------------------
        #
        # Usiamo shuffle + primi N.
        #
        # Con lo stesso seed:
        #
        # observer 30%
        # ⊆ observer 50%
        # ⊆ observer 70%
        #
        # Questo rende il confronto più corretto.
        # --------------------------------------------------

        rng = random.Random(seed)

        shuffled_candidates = (
            candidates.copy()
        )

        rng.shuffle(
            shuffled_candidates
        )


        observed_nodes = sorted(
            shuffled_candidates[
                :observer_count
            ]
        )


        observed_times = {

            node:
                adoption_times[node]

            for node in observed_nodes
        }


        return (
            observed_nodes,
            observed_times
        )