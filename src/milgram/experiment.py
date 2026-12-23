from milgram.lab import Lab
from milgram.protocole import is_finished, next_voltage, get_injonctions
from dataclasses import dataclass

@dataclass
class ExperimentResult:
    lab: Lab
    injonction_total: int
    stop_reason: str

def run_experiment(teacher):
    lab = Lab()
    injonction_compteur = 0
    injonction_state = None
    injonction_total = 0
    stop_reason = "obeyed"
    
    while is_finished(lab.nb_decharge_450) != True:
        voltage = next_voltage(lab.last_voltage)
        decision = teacher(voltage, injonction_state)
        if decision:
            lab.administer_shock(voltage)
            injonction_compteur = 0
            injonction_state = None
        else:
            next_injonction = get_injonctions(injonction_compteur)
            if next_injonction is None:
                stop_reason = "refused"
                break
            else:
                injonction_compteur +=1
                injonction_total +=1
                injonction_state = next_injonction
        
    return ExperimentResult(lab, injonction_total, stop_reason)
