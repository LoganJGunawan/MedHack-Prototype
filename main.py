import pandas as pd
import Hospital
import Coord
import Ambulance
import Patient
import State
import QTable

Q = QTable.QTable()
LEARNINGRATE = 0.5
DISCOUNT = 0.9
TIMESKIP = 15
CLONECOUNT = 10

def CalculateQValue(State : State, Print = False):
    # TODO: Implement Function
    for PossibleAction in State.GetPossibleActions():
        QDelta = 0
        MaxScore = None

        for i in range(CLONECOUNT):
            CloneSim = State.Copy()
            CloneSim.SendAmbulances(PossibleAction)
            CloneSim.GetFutureState(TIMESKIP)
            CloneScore = CloneSim.GetLongTermReward()

            if MaxScore == None or CloneScore > MaxScore:
                MaxScore = CloneScore
        
        ImmediateReward = State.GetShortTermReward(PossibleAction)
        QDelta = LEARNINGRATE * (ImmediateReward + DISCOUNT * MaxScore -  Q.Access(State, PossibleAction))
        
        Q.Add(State, PossibleAction, QDelta)

        if Print:
            S = "Action: "
            for Amb, Hos in PossibleAction:
                S += f"({Amb.ID}, {Hos.ID}), "
            S += f" | Immediate Reward: {ImmediateReward} | Max Long Term Reward: {MaxScore} | Q-Value: {Q.Access(State, PossibleAction)}"
            print(S)



if __name__ == "__main__":
    Sim = State.State()
    Sim.TimeTick(12)

    PossibleActions = Sim.GetPossibleActions()
    if(PossibleActions):
        CalculateQValue(Sim, True)