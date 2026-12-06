import json

from ollama import chat


# --------------------------------------------------
# DESCRIZIONE DEI PROFILI
# --------------------------------------------------

PROFILE_DESCRIPTIONS = {

    "scettico": (
        "Tendi a essere diffidente verso informazioni non verificate, "
        "affermazioni sensazionalistiche e promesse eccessive. "
        "Di solito condividi con difficoltà, ma il tuo comportamento "
        "non è una regola assoluta: puoi condividere un contenuto "
        "se appare sufficientemente plausibile, rilevante o convincente."
    ),

    "prudente": (
        "Valuti attentamente un contenuto prima di condividerlo. "
        "Tendi a evitare informazioni dubbie o poco supportate, "
        "ma puoi condividere contenuti che appaiono plausibili, "
        "rilevanti o utili. Il tuo profilo rappresenta una tendenza, "
        "non una regola automatica."
    ),

    "neutrale": (
        "Non sei particolarmente prudente né impulsivo. "
        "Valuti soprattutto il contenuto, la sua plausibilità, "
        "la rilevanza e il contesto. Puoi quindi scegliere SHARE "
        "oppure IGNORE a seconda della situazione."
    ),

    "fiducioso": (
        "Tendi a fidarti maggiormente delle informazioni ricevute "
        "e sei generalmente propenso alla condivisione. "
        "Tuttavia non condividi automaticamente tutto: "
        "puoi ignorare contenuti che appaiono chiaramente "
        "inverosimili, incoerenti o sospetti."
    ),

    "impulsivo": (
        "Tendi a prendere decisioni rapidamente e sei attratto "
        "da contenuti sorprendenti, urgenti o emotivamente coinvolgenti. "
        "Sei generalmente molto propenso alla condivisione, "
        "ma questo non significa che devi sempre scegliere SHARE."
    )
}


# --------------------------------------------------
# FORMATO DELLA RISPOSTA
# --------------------------------------------------

DECISION_SCHEMA = {

    "type": "object",

    "properties": {

        "action": {
            "type": "string",
            "enum": [
                "SHARE",
                "IGNORE"
            ]
        },

        "reason": {
            "type": "string"
        }
    },

    "required": [
        "action",
        "reason"
    ],

    "additionalProperties": False
}


# --------------------------------------------------
# AGENTE LLM
# --------------------------------------------------

class LLMAgent:

    def __init__(
        self,
        agent_id,
        profile,
        model="qwen3:4b-instruct"
    ):

        if profile not in PROFILE_DESCRIPTIONS:

            raise ValueError(
                f"Profilo non valido: {profile}"
            )

        self.agent_id = agent_id
        self.profile = profile
        self.model = model

        self.profile_description = (
            PROFILE_DESCRIPTIONS[profile]
        )

        self.memory = []


    # --------------------------------------------------
    # DECISIONE SHARE / IGNORE
    # --------------------------------------------------

    def decide(
        self,
        message,
        sender,
        exposure_number
    ):

        # ----------------------------------------------
        # MEMORIA DELLE ESPOSIZIONI PRECEDENTI
        # ----------------------------------------------

        if self.memory:

            memory_text = "\n".join(

                [
                    (
                        f"- Esposizione "
                        f"{item['exposure_number']} "
                        f"da {item['sender']}: "
                        f"{item['action']} "
                        f"({item['reason']})"
                    )

                    for item in self.memory
                ]
            )

        else:

            memory_text = (
                "Nessuna esposizione precedente."
            )


        # ----------------------------------------------
        # SYSTEM PROMPT
        # ----------------------------------------------

        system_prompt = """
Stai simulando il comportamento di un utente
all'interno di un social network.

Devi decidere se l'utente condividerebbe oppure
ignorerebbe il contenuto ricevuto.

IMPORTANTE:

Il profilo comportamentale rappresenta una TENDENZA,
non una regola deterministica.

Non devi quindi applicare associazioni automatiche come:

- scettico = sempre IGNORE
- prudente = sempre IGNORE
- fiducioso = sempre SHARE
- impulsivo = sempre SHARE

La decisione deve derivare dalla combinazione di più fattori:

1. profilo comportamentale dell'utente;
2. contenuto specifico del messaggio;
3. plausibilità percepita del contenuto;
4. eventuale carattere emotivo, urgente o sensazionalistico;
5. numero di volte in cui l'utente è stato esposto al contenuto;
6. esposizioni precedenti memorizzate;
7. eventuale ricezione dello stesso contenuto da utenti differenti.

Le esposizioni ripetute possono aumentare moderatamente
la familiarità o la percezione che il contenuto sia diffuso,
creando una forma di social proof.

Tuttavia una nuova esposizione NON deve automaticamente
trasformare IGNORE in SHARE.

Allo stesso modo, una decisione precedente di IGNORE
non obbliga l'utente a ignorare per sempre.

L'utente deve rivalutare il contenuto alla luce
del nuovo contesto.

Non devi stabilire quale sia la scelta
oggettivamente corretta.

Devi simulare una decisione plausibile e coerente
con il profilo e con la situazione.

Le uniche azioni possibili sono:

SHARE
IGNORE

La risposta deve contenere:

- action
- una breve reason
"""


        # ----------------------------------------------
        # INPUT DELL'AGENTE
        # ----------------------------------------------

        user_prompt = f"""
AGENTE

ID:
{self.agent_id}

Profilo:
{self.profile}

Descrizione comportamentale:
{self.profile_description}


EVENTO ATTUALE

Mittente:
{sender}

Numero di esposizione:
{exposure_number}


STORIA DELLE ESPOSIZIONI PRECEDENTI

{memory_text}


CONTENUTO RICEVUTO

{message}


Valuta complessivamente:

- il tuo profilo;
- le caratteristiche del contenuto;
- la plausibilità percepita;
- le esposizioni precedenti;
- il fatto che il contenuto possa essere stato ricevuto
  più volte o da persone differenti.

Decidi se questo specifico utente,
in questa specifica situazione,
sceglierebbe SHARE oppure IGNORE.
"""


        # ----------------------------------------------
        # CHIAMATA A QWEN
        # ----------------------------------------------

        response = chat(

            model=self.model,

            messages=[

                {
                    "role": "system",
                    "content": system_prompt
                },

                {
                    "role": "user",
                    "content": user_prompt
                }
            ],

            format=DECISION_SCHEMA,

            # Manteniamo il comportamento controllato
            # e riproducibile.
            options={
                "temperature": 0
            },

            think=False
        )


        # ----------------------------------------------
        # LETTURA RISPOSTA
        # ----------------------------------------------

        raw_output = (
            response.message.content
        )


        try:

            result = json.loads(
                raw_output
            )

        except json.JSONDecodeError:

            raise ValueError(
                "Risposta LLM non interpretabile:\n"
                + raw_output
            )


        action = (
            result["action"]
            .upper()
            .strip()
        )

        reason = (
            result["reason"]
            .strip()
        )


        # ----------------------------------------------
        # CONTROLLO
        # ----------------------------------------------

        if action not in {
            "SHARE",
            "IGNORE"
        }:

            raise ValueError(
                f"Azione non valida: {action}"
            )


        # ----------------------------------------------
        # AGGIORNAMENTO MEMORIA
        # ----------------------------------------------

        self.memory.append({

            "sender":
                sender,

            "exposure_number":
                exposure_number,

            "action":
                action,

            "reason":
                reason
        })


        return {

            "action":
                action,

            "reason":
                reason
        }