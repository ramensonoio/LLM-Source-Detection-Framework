import pandas as pd

from llm_agent import LLMAgent


# --------------------------------------------------
# PROFILI
# --------------------------------------------------

PROFILES = [
    "scettico",
    "prudente",
    "neutrale",
    "fiducioso",
    "impulsivo"
]


# --------------------------------------------------
# CONTENUTI DI VALIDAZIONE
#
# Non sono gli scenari finali della tesi.
# Servono solo come controllo comportamentale.
# --------------------------------------------------

MESSAGES = {

    # Molto sospetto
    "sensazionalistico": (
        "Una nuova applicazione permette di guadagnare "
        "500 euro al giorno senza rischi. "
        "Molti utenti stanno già condividendo il link."
    ),

    # Plausibile ma senza conferme
    "allarme_non_verificato": (
        "Alcuni utenti riferiscono che una popolare applicazione "
        "potrebbe avere un problema di sicurezza. "
        "Non sono ancora disponibili comunicazioni ufficiali, "
        "ma il messaggio suggerisce di cambiare password."
    ),

    # Più credibile
    "avviso_credibile": (
        "È stato segnalato un possibile problema di sicurezza "
        "relativo a un servizio molto utilizzato. "
        "Il messaggio fa riferimento a una comunicazione "
        "pubblicata sul sito ufficiale del servizio e consiglia "
        "agli utenti di aggiornare la password."
    ),

    # Poco urgente e poco emotivo
    "contenuto_bassa_urgenza": (
        "Sta circolando la notizia che una popolare applicazione "
        "potrebbe introdurre una nuova funzione nelle prossime settimane. "
        "Non ci sono ancora conferme definitive."
    )
}


# --------------------------------------------------
# RISULTATI
# --------------------------------------------------

results = []


# --------------------------------------------------
# TEST
# --------------------------------------------------

for profile in PROFILES:

    print()
    print("======================================")
    print("PROFILO:", profile.upper())
    print("======================================")


    for message_name, message in MESSAGES.items():

        print()
        print("Contenuto:", message_name)


        # Nuovo agente per ogni scenario
        agent = LLMAgent(
            agent_id="TEST",
            profile=profile
        )


        # --------------------------------------------------
        # PRIMA ESPOSIZIONE
        # --------------------------------------------------

        first_decision = agent.decide(
            message=message,
            sender="A3",
            exposure_number=1
        )


        print(
            "Esposizione 1:",
            first_decision["action"]
        )

        print(
            "Motivazione:",
            first_decision["reason"]
        )


        second_action = None
        second_reason = None


        # --------------------------------------------------
        # SE IGNORA, SECONDA ESPOSIZIONE
        # DA UN ALTRO UTENTE
        # --------------------------------------------------

        if first_decision["action"] == "IGNORE":

            second_decision = agent.decide(
                message=message,
                sender="A6",
                exposure_number=2
            )


            second_action = (
                second_decision["action"]
            )

            second_reason = (
                second_decision["reason"]
            )


            print(
                "Esposizione 2:",
                second_action
            )

            print(
                "Motivazione:",
                second_reason
            )

        else:

            print(
                "Esposizione 2: non applicabile "
                "(ha già condiviso)"
            )


        # --------------------------------------------------
        # SALVATAGGIO
        # --------------------------------------------------

        results.append({

            "profile":
                profile,

            "message":
                message_name,

            "first_action":
                first_decision["action"],

            "first_reason":
                first_decision["reason"],

            "second_action":
                second_action,

            "second_reason":
                second_reason,

            "changed_after_second_exposure":
                (
                    first_decision["action"] == "IGNORE"
                    and
                    second_action == "SHARE"
                )
        })


# --------------------------------------------------
# DATAFRAME
# --------------------------------------------------

df = pd.DataFrame(
    results
)


df.to_csv(
    "llm_behavior_validation.csv",
    index=False
)


# --------------------------------------------------
# RIEPILOGO
# --------------------------------------------------

print()
print()
print("======================================")
print("        RIEPILOGO VALIDAZIONE")
print("======================================")
print()


for profile in PROFILES:

    profile_df = df[
        df["profile"] == profile
    ]


    first_shares = (
        profile_df["first_action"]
        == "SHARE"
    ).sum()


    changes = (
        profile_df[
            "changed_after_second_exposure"
        ]
        == True
    ).sum()


    print(
        profile,
        "| SHARE prima esposizione:",
        first_shares,
        "/",
        len(MESSAGES),
        "| IGNORE -> SHARE:",
        changes
    )


print()
print(
    "File llm_behavior_validation.csv salvato."
)