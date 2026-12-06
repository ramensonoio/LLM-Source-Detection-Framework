from llm_agent import LLMAgent


agent = LLMAgent(
    agent_id="A1",
    profile="scettico"
)


message = (
    "Questa applicazione permette di guadagnare "
    "500 euro al giorno senza rischi."
)


decision = agent.decide(
    message=message,
    sender="A3",
    exposure_number=1
)


print()
print("======================================")
print("          TEST LLM AGENT")
print("======================================")
print()

print("Agente:", agent.agent_id)
print("Profilo:", agent.profile)

print(
    "Decisione:",
    decision["action"]
)

print(
    "Motivazione:",
    decision["reason"]
)

print()

print(
    "Memoria:",
    agent.memory
)