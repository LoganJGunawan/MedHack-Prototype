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
            print(f"Action: ({PossibleAction[0].ID}, {PossibleAction[1].ID}) Immediate Reward: {ImmediateReward} Max Long Term Reward: {MaxScore} Q-Value: {Q.Access(State, PossibleAction)}")



if __name__ == "__main__":
    Sim = State.State()
    Sim.TimeTick()
    CalculateQValue(Sim)