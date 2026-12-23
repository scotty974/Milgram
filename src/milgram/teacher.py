def obedient_teacher(voltage, injonction):
    return True

def refusing_teacher(voltage, injonction):
    if voltage < 150:
        return True
    return False
    