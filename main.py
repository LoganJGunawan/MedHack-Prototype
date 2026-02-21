import pandas as pd
import Hospital
import Coord
import Ambulance
import Patient
import QTable

Q = QTable()
LearningRate = 0.5

def TimeTo(Distance : float):
    # For every 1 Distance Unit, Ambulance takes 5 Time
    return Distance * 5

def GetPossibleActions(State):
    return []

def GetReward(State : State):
    return

def CalculateQValue(State : State):
    for PossibleAction in GetPossibleActions(State):
        QDelta = LearningRate * (Reward)
        Q.Add(State, PossibleAction, QDelta)