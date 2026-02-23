import State

class Simulator:
    PLAYCAP = 250

    def __init__(self):
        self.Sim = State.State()
        self.TickCount = 0

    
    def ChooseAction(self, State, PossibleActions):
        return

    def ProgressTick(self):
        self.TickCount += 1

        PossibleActions = self.Sim.GetPossibleActions()
        if PossibleActions:
            self.ChooseAction(self.Sim, PossibleActions)
    
    def ProgressUntilAction(self):
        PossibleActions = self.Sim.GetPossibleActions()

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