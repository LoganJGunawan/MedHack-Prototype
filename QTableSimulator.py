import Simulator
import State
import QTable
from itertools import product

class QTableSimulator(Simulator.Simulator):
    def __init__(self, LearningRate, TimeSkip, Discount, CloneCount, Seed):
        # QSim = QTableSimulator(0.1, 25, 0.9, 30, 5)
        self.LEARNINGRATE = LearningRate
        self.TIMESKIP = TimeSkip
        self.DISCOUNT = Discount
        self.CLONECOUNT = CloneCount
        self.Q = QTable.QTable()
        super().__init__(Seed)
    
    def GetOptions(self, State):
        PossibleActions = []

        FreeAmbulances = [Ambulance for Ambulance in State.Ambulances if Ambulance.DestinationHospital is None]
        if(len(FreeAmbulances) == 0):
            return PossibleActions

        HospitalOptions = State.Hospitals
        AllAssignments = product(HospitalOptions, repeat=len(FreeAmbulances))

        for Assignment in AllAssignments:
            Skip = False
            Action = []

            # Keep already assigned ambulances fixed
            for Ambulance in State.Ambulances:
                if Ambulance.DestinationHospital is not None:
                    Action.append((Ambulance, Ambulance.DestinationHospital))

            # Add new assignments
            for Ambulance, Hospital in zip(FreeAmbulances, Assignment):

                if(Ambulance.Patient.SeverityLevel == 5 and State.ClosestValidHospital(Ambulance.Patient) != Hospital):
                    Skip = True
                    continue

                if(Hospital.CodeYellow and Ambulance.Patient.SeverityLevel < 5):
                    Skip = True
                    continue

                if(Ambulance.Patient.FacilityA and not Hospital.FacilityA):
                    Skip = True
                    continue

                if(Ambulance.Patient.FacilityB and not Hospital.FacilityB):
                    Skip = True
                    continue

                if(Ambulance.Patient.FacilityC and not Hospital.FacilityC):
                    Skip = True
                    continue
                
                Action.append((Ambulance, Hospital))
            
            if(Skip):
                continue

            PossibleActions.append(Action)

        return PossibleActions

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
            
            # REMOVED IMMEDIATE REWARD BECAUSE IMMEDIATE REWARD DOES NOT SEEM TO APPEAR WITHIN THE CIRCUMSTANCES OF THE SCENARIO
            
            #ImmediateReward = State.GetShortTermReward(PossibleAction)
            #QDelta = self.LEARNINGRATE * (ImmediateReward + self.DISCOUNT * MaxScore -  self.Q.Access(State, PossibleAction))
            
            QDelta = self.LEARNINGRATE * (MaxScore -  self.Q.Access(State, PossibleAction))

            self.Q.Add(State, PossibleAction, QDelta)
            ActionQValue = self.Q.Access(State, PossibleAction)

            if BestQValue is None or ActionQValue > BestQValue:
                BestQValue = ActionQValue
                BestMove = PossibleAction

            if Print:
                S = "Action: "
                for Amb, Hos in PossibleAction:
                    S += f"({Amb.ID}, {Hos.ID}), "
                #S += f" | Immediate Reward: {ImmediateReward} | Max Long Term Reward: {MaxScore} | Q-Value: {self.Q.Access(State, PossibleAction)}"
                S += f" | Max Long Term Reward: {MaxScore} | Q-Value: {self.Q.Access(State, PossibleAction)}"
                print(S)
        
        return BestMove
    

if __name__ == "__main__":
    QSim = QTableSimulator(0.1, 25, 0.9, 30, 5)
    QSim.AutoPlay()
    QSim.GetStats()