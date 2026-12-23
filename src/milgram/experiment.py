from milgram.lab import Lab
from milgram.protocole import is_finished, next_voltage, get_injonctions

def run_experiment(teacher):
    lab = Lab()
    injonction_compteur = 0
    injonction_state = None
    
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
                break
            else:
                injonction_compteur +=1
                injonction_state = next_injonction
        
    return lab
            
        
        
        
        
    