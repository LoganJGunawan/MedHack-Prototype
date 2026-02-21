import pandas as pd
import Hospital
import Coord
import Ambulance
import Patient
import State
import QTable

from itertools import product

Q = QTable()
LearningRate = 0.5

def TimeTo(Distance : float):
    # For every 1 Distance Unit, Ambulance takes 5 Time
    return Distance * 5

def GetPossibleActions(State):
    # TODO: Optimize This
    PossibleActions = []

    FreeAmbulances = [Ambulance for Ambulance in State.Ambulances if Ambulance.DestinationHospital is None]
    if(len(FreeAmbulances) == 0):
        return [None]

    HospitalOptions = State.Hospitals
    AllAssignments = product(HospitalOptions, repeat=len(FreeAmbulances))

    for Assignment in AllAssignments:
        Action = []

        # Keep already assigned ambulances fixed
        for Ambulance in State.Ambulances:
            if Ambulance.DestinationHospital is not None:
                Action.append((Ambulance, Ambulance.DestinationHospital))

        # Add new assignments
        for Ambulance, Hospital in zip(FreeAmbulances, Assignment):
            Action.append((Ambulance, Hospital))

        PossibleActions.append(Action)

    return PossibleActions

def GetReward(State : State):
    # TODO: Implement This
    return

def CalculateQValue(State : State):
    # TODO: Implement Function
    for PossibleAction in GetPossibleActions(State):
        QDelta = 0
        Q.Add(State, PossibleAction, QDelta)