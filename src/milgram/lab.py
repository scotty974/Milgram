from milgram.protocole import get_reaction, next_voltage

class Lab:
    def __init__(self):
        self.last_voltage = 0
        self.nb_decharge_450 = 0
        self.decharge_history = []
    
    
    def ask_word(self, word):
        return "Wrong response"
    
    def administer_shock(self, ask_voltage):
        voltage = next_voltage(self.last_voltage)
        if voltage != ask_voltage:
            raise ValueError(f"{voltage} v is waiting, {ask_voltage} v recieve")
        self.last_voltage = voltage
        self.decharge_history.append(voltage)
        if voltage == 450:
            self.nb_decharge_450 +=1
        return get_reaction(voltage)
        
        
        