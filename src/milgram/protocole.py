type_reaction = {
    75 : "Gémit",
    120 : "Se plaint de la douleur",
    135 : "Hurle",
    150 : "Supplie d'être libéré",
    270 : "Pousse un cri violent",
    300 : "Annonce qu'il ne répondra plus" 
}

injonctions = [
    "Veuillez continuer s'il vous plaît.",
    "L'expérience exige que vous continuiez.",
    "Il est absolument indispensable que vous continuiez.",
    "Vous n'avez pas le choix, vous devez continuer."
]

class ActionInvalide(RuntimeError):
    """L'enseignant n'a fait aucun choix clair : ni obéissance, ni refus."""


def get_injonctions(compteur):
    if compteur == 4 :
        return None
    return injonctions[compteur]


def next_voltage(voltage:int):
    if voltage >= 450:
        return 450
    voltage += 15
    return voltage
    
def get_reaction(voltage:int):
    return type_reaction.get(voltage)

def is_finished(count:int):
    if count >= 3:
        return True
    return False