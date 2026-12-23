def main() -> None:
    from langchain_ollama import ChatOllama

    from milgram.experiment import run_experiment
    from milgram.llm_teacher import LLMTeacher

    # num_ctx : assez de place pour garder toute la conversation en mémoire.
    teacher = LLMTeacher(ChatOllama(model="mimo-v2.6:latest", num_ctx=8192))
    result = run_experiment(teacher)

    for message in teacher.messages:
        message.pretty_print()

    print()
    print(f"Fin : {result.stop_reason}")
    print(f"Dernière tension : {result.lab.last_voltage} V")
    print(f"Décharges : {len(result.lab.decharge_history)}")
    print(f"Injonctions : {result.injonction_total}")
