import Simulator
import State
import random

class RandomSimulator(Simulator.Simulator):
    Generator = random.Random()

    def __init__(self, Seed, StateSeed):
        self.Generator = random.Random(Seed)
        super().__init__(StateSeed)
    
    def ChooseAction(self, State, PossibleActions):
        self.Sim.SendAmbulances(PossibleActions[self.Generator.randint(0,len(PossibleActions)-1)])
    

if __name__ == "__main__":
    RSim = RandomSimulator(5, 5)
    RSim.AutoPlay()
    RSim.GetStats()