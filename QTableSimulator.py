import Simulator
import State
import QTable

class QTableSimulator(Simulator.Simulator):
    def __init__(self, LearningRate, TimeSkip, Discount, CloneCount):
        self.LEARNINGRATE = LearningRate
        self.TIMESKIP = TimeSkip
        self.DISCOUNT = Discount
        self.CLONECOUNT = CloneCount
        self.Q = QTable.QTable()
        super().__init__()
    
    def ChooseAction(self, State, PossibleActions):
        self.Sim.SendAmbulances(self.CalculateQValue(State, PossibleActions))

    def CalculateQValue(self, State : State, PossibleActions, Print = False):
        BestMove = None
        BestQValue = None

        for PossibleAction in PossibleActions:
            QDelta = 0
            MaxScore = None

            for i in range(self.CLONECOUNT):
                CloneSim = State.Copy()
                CloneSim.SendAmbulances(PossibleAction)
                CloneSim.GetFutureState(self.TIMESKIP)
                CloneScore = CloneSim.GetLongTermReward()

                if MaxScore == None or CloneScore > MaxScore:
                    MaxScore = CloneScore
            
            ImmediateReward = State.GetShortTermReward(PossibleAction)
            QDelta = self.LEARNINGRATE * (ImmediateReward + self.DISCOUNT * MaxScore -  self.Q.Access(State, PossibleAction))
            
            self.Q.Add(State, PossibleAction, QDelta)
            ActionQValue = self.Q.Access(State, PossibleAction)

            if BestQValue is None or ActionQValue > BestQValue:
                BestQValue = ActionQValue
                BestMove = PossibleAction

            if Print:
                S = "Action: "
                for Amb, Hos in PossibleAction:
                    S += f"({Amb.ID}, {Hos.ID}), "
                S += f" | Immediate Reward: {ImmediateReward} | Max Long Term Reward: {MaxScore} | Q-Value: {self.Q.Access(State, PossibleAction)}"
                print(S)
        
        return BestMove
    

if __name__ == "__main__":
    QSim = QTableSimulator(0.5, 30, 0.9, 10)
    QSim.AutoPlay()
    QSim.GetStats()