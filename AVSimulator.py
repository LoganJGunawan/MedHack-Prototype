import Simulator
import State
import random

class AVSimulator(Simulator.Simulator):
    def __init__(self, StateSeed):
        super().__init__(StateSeed)

    def ChooseAction(self, State, PossibleActions):
        Action = []
        FreeAmbulances = [Ambulance for Ambulance in State.Ambulances if Ambulance.DestinationHospital is None]
        if(len(FreeAmbulances) == 0):
            return
        
        for Ambulance in FreeAmbulances:
            Action.append((Ambulance, State.ClosestValidHospital(Ambulance.Patient)))
        
        State.SendAmbulances(Action)
    

if __name__ == "__main__":
    RSim = AVSimulator(5)
    RSim.AutoPlay()
    RSim.GetStats()