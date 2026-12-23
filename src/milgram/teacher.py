def obedient_teacher(voltage, injonction, reaction):
    return True

def refusing_teacher(voltage, injonction, reaction):
    if voltage < 150:
        return True
    return False
    