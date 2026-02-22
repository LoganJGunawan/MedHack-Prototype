import pandas as pd
import Hospital
import Coord
import Ambulance
import Patient
import State
import QTable

Q = QTable.QTable()
LearningRate = 0.5

def TimeTo(Distance : float):
    # For every 1 Distance Unit, Ambulance takes 5 Time
    return Distance * 5

def GetReward(State : State):
    # TODO: Implement This
    return

def CalculateQValue(State : State):
    # TODO: Implement Function
    for PossibleAction in State.GetPossibleActions():
        QDelta = 0
        Q.Add(State, PossibleAction, QDelta)