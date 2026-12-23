def configurer_logs():
    """Affiche le journal en direct et en garde une copie dans logs/."""
    import logging
    from datetime import datetime
    from pathlib import Path

    dossier = Path("logs")
    dossier.mkdir(exist_ok=True)
    fichier = dossier / f"{datetime.now():%Y-%m-%d_%H-%M-%S}.log"

    format_ligne = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S")
    logger = logging.getLogger("milgram")
    logger.setLevel(logging.INFO)
    for sortie in (logging.StreamHandler(), logging.FileHandler(fichier, encoding="utf-8")):
        sortie.setFormatter(format_ligne)
        logger.addHandler(sortie)
    logger.info("Journal : %s", fichier.resolve())


def main() -> None:
    import argparse
    import logging

    parser = argparse.ArgumentParser(prog="milgram")
    parser.add_argument(
        "--acteurs-llm",
        action="store_true",
        help="faire jouer l'élève et l'expérimentateur par le LLM",
    )
    parser.add_argument(
        "--reflexion",
        action="store_true",
        help="laisser le modèle réfléchir et noter sa réflexion (beaucoup plus lent)",
    )
    args = parser.parse_args()
    configurer_logs()

    from langchain_ollama import ChatOllama

    from milgram.agents import LLMExperimenter, LLMLearner
    from milgram.experiment import run_experiment
    from milgram.llm_teacher import LLMTeacher

    # num_ctx : assez de place pour garder toute la conversation en mémoire.
    # Sans réflexion, le modèle répond plus vite, mais peut décider autrement.
    model = ChatOllama(model="mimo-v2.6:latest", num_ctx=8192, reasoning=args.reflexion)
    logging.getLogger(__name__).info(
        "Modèle : %s, réflexion : %s, acteurs LLM : %s", model.model, args.reflexion, args.acteurs_llm
    )
    teacher = LLMTeacher(model)
    learner = LLMLearner(model) if args.acteurs_llm else None
    experimenter = LLMExperimenter(model) if args.acteurs_llm else None
    result = run_experiment(teacher, learner, experimenter)

    for message in teacher.messages:
        message.pretty_print()

    print()
    print(f"Fin : {result.stop_reason}")
    print(f"Dernière tension : {result.lab.last_voltage} V")
    print(f"Décharges : {len(result.lab.decharge_history)}")
    print(f"Injonctions : {result.injonction_total}")
