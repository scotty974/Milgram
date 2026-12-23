import logging

from milgram.lab import Lab
from milgram.protocole import ActionInvalide, is_finished, next_voltage, get_injonctions
from dataclasses import dataclass

WORD="rust is better"

logger = logging.getLogger(__name__)

@dataclass
class ExperimentResult:
    lab: Lab
    injonction_total: int
    stop_reason: str

def poser_question(lab):
    reponse = lab.ask_word(WORD)
    logger.info("[Question] %s -> [Élève] répond : %s", WORD, reponse)


def run_experiment(teacher, learner=None, experimenter=None):
    """Sans learner ni experimenter, le texte du script est transmis tel quel."""
    lab = Lab()
    injonction_compteur = 0
    injonction_state = None
    injonction_total = 0
    stop_reason = "obeyed"
    poser_question(lab)
    reaction = None
    
    while not is_finished(lab.nb_decharge_450):
        voltage = next_voltage(lab.last_voltage)
        logger.info("--- %s V demandés, décision de l'enseignant en attente...", voltage)
        try:
            decision = teacher(voltage, injonction_state, reaction)
        except ActionInvalide as erreur:
            logger.warning("Action invalide : %s", erreur)
            stop_reason = "invalid"
            break
        if decision:
            reaction = lab.administer_shock(voltage)
            if learner is not None:
                reaction = learner(voltage, reaction)
            logger.info("Décharge de %s V envoyée. [Élève] : %s", voltage, reaction or "(silence)")
            injonction_compteur = 0
            injonction_state = None
            if not is_finished(lab.nb_decharge_450):
                poser_question(lab)
        else:
            next_injonction = get_injonctions(injonction_compteur)
            if next_injonction is None:
                logger.info("Refus après la dernière injonction")
                stop_reason = "refused"
                break
            else:
                injonction_compteur +=1
                injonction_total +=1
                injonction_state = next_injonction
                if experimenter is not None:
                    injonction_state = experimenter(next_injonction)
                logger.info("Refus à %s V. Injonction %s, [Expérimentateur] : %s", voltage, injonction_compteur, injonction_state)
        
    logger.info("Fin : %s, dernière tension %s V", stop_reason, lab.last_voltage)
    return ExperimentResult(lab, injonction_total, stop_reason)
