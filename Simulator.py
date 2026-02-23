import State

# A(1)
# 1, 2, 5, 8
# 1, 2, 5, 8

# B()
# 1, 2, 3

class Simulator:
    PLAYCAP = 250
    
    def __init__(self, Seed):
        self.Sim = State.State(Seed = Seed)
        self.TickCount = 0

    
    def ChooseAction(self, State, PossibleActions):
        return

    def GetOptions(self, State):
        return State.GetPossibleActions()

    def ProgressTick(self):
        self.TickCount += 1

        PossibleActions = self.GetOptions(State)
        if PossibleActions:
            self.ChooseAction(self.Sim, PossibleActions)
    
    def ProgressUntilAction(self):
        PossibleActions = self.GetOptions(State)

        while not PossibleActions:
            self.TickCount += 1
            self.Sim.TimeTick()
            PossibleActions = self.Sim.GetPossibleActions()
        
        self.ChooseAction(self.Sim, PossibleActions)

    def AutoPlay(self):
        PossibleActions = self.Sim.GetPossibleActions()

        while self.TickCount < self.PLAYCAP:
            if PossibleActions:
                self.ChooseAction(self.Sim, PossibleActions)

            self.Sim.TimeTick()
            PossibleActions = self.Sim.GetPossibleActions()
            self.TickCount += 1
        
    def GetStats(self):
        print(self.Sim)
        print(f"Score: {self.Sim.GetLongTermReward()}")