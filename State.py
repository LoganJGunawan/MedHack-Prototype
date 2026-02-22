import Patient
import Ambulance
import random
import IDGenerator

import Hospital
import Coord

from itertools import product
import copy

class State:
    # Short Term Reward Weights
    AMBULANCEDISTANCEREWARD = 3
    FINISHEDAMBULANCEREWARD = 1

    # Long Term Reward Weights
    PATIENTFINISHEDDISPATCHINGREWARD = 0.02
    PATIENTFINISHEDTREATINGREWARD = 10
    PATIENTDEATHPENALTY = -10
    PATIENTWAITINGPENALTY = -0.05
    HOSPITALBACKLOGPENALTY = -2
    CODEYELLOWPENALTY = -2

    # DisasterFrequencyLevel:
    # 1 - Very Low Disaster Frequencies
    # 2 - Low Disaster Frequencies
    # 3 - Medium Disaster Frequencies
    # 4 - High Disaster Frequency
    # 5 - Extreme Disaster Frequency
    def __init__(self, 
                 Patients = [], 
                 Hospitals = None, 
                 FinishedPatients = [], 
                 Ambulances = [], 
                 FinishedAmbulances = [],
                 DisasterFrequencyLevel = 3,
                 Time = 0,
                 IDGen = None):
        
        if(IDGen is None):
            self.IDGenerator = IDGenerator.IDGenerator()
        else:
            self.IDGenerator = IDGen

        self.Patients = Patients[:]
        
        if(Hospitals is None):
            self.Hospitals = [Hospital.Hospital(200, Coord.Coord(2,5), 90, 12, True, True, True, 5),
                              Hospital.Hospital(201, Coord.Coord(5,8), 50, 10, False, True, True, 3),
                              Hospital.Hospital(202, Coord.Coord(12,12), 20, 4, False, False, False, 2)]
        else:
            self.Hospitals = Hospitals[:]

        self.FinishedPatients = FinishedPatients[:]
        self.Ambulances = Ambulances[:]
        self.FinishedAmbulances = FinishedAmbulances[:]
        self.DisasterFrequencyLevel = DisasterFrequencyLevel
        self.Time = Time

    def GetLongTermReward(self):
        LongTermReward = 0

        for Patient in self.Patients:
            LongTermReward -= Patient.TimeWithoutTreatment * self.PATIENTWAITINGPENALTY * Patient.SeverityLevel
            if(Patient.Administered):
                LongTermReward += Patient.SeverityLevel * self.PATIENTFINISHEDDISPATCHINGREWARD

        for Patient in self.FinishedPatients:
            if(Patient.Alive):
                LongTermReward += Patient.TimeWithoutTreatment / Patient.SeverityLevel
                LongTermReward += self.PATIENTFINISHEDTREATINGREWARD
            else:
                LongTermReward -= self.PATIENTDEATHPENALTY

        for Hospital in self.Hospitals:
            if Hospital.CodeYellow:
                LongTermReward += self.CODEYELLOWPENALTY
            
            # TODO: Implement Backlog penalty

        return LongTermReward

    def GetShortTermReward(self, ActionList):
        ShortTermReward = 0
        
        for Ambulance, Hospital in ActionList:
            ShortTermReward += self.AMBULANCEDISTANCEREWARD * 1/Ambulance.Location.DistanceTo(Hospital.Location)

        ShortTermReward += self.FINISHEDAMBULANCEREWARD * len(self.FinishedAmbulances)

        return ShortTermReward

    def GetFutureState(self, TimeSkip = 10):
        for i in range(TimeSkip):
            self.TimeTick()

            PossibleActions = self.GetPossibleActions()
            if(len(PossibleActions) > 0):
                self.SendAmbulances(PossibleActions[random.randint(0,len(PossibleActions) - 1)])

    def SpawnEmergency(self):
        # Spawn a new emergency
        FacilityNeeded = random.randint(1,6)
        NewPatient = Patient.Patient(self.IDGenerator.NextPatient(), 
                             Coord.Coord(random.randint(1,12), random.randint(1,12)),
                             random.randint(1,5), 
                                FacilityNeeded == 1,
                                FacilityNeeded == 2, 
                                FacilityNeeded == 3)
        
        self.Patients.append(NewPatient)
        
        # Set an ambulance to pick up this Patient
        Amb = Ambulance.Ambulance(self.IDGenerator.NextAmbulance(), NewPatient)
        self.Ambulances.append(Amb)


        """
        RNG = random.randint(1,200)
        if(RNG > 10 * self.DisasterFrequencyLevel):
            # Spawn a new emergency
            FacilityNeeded = random.randint(1,6)
            NewPatient = Patient(self.IDGenerator.NextPatient(), random.randint(1,5), 
                                 FacilityNeeded == 1,
                                 FacilityNeeded == 2, 
                                 FacilityNeeded == 3)
            
            self.Patients.append(NewPatient)
            
            # Set an ambulance to pick up this Patient
            Ambulance = Ambulance(self.IDGenerator.NextAmbulance(), NewPatient)
            self.Ambulances.append(Ambulance)

            # Chance to Spawn another emergency this time tick
            if(RNG > 15 * self.DisasterFrequencyLevel):
                self.SpawnEmergency()
        """

    def TimeTick(self):
        self.Time = self.Time + 1

        self.SpawnEmergency()

        DeletingAmbulances = []

        for Ambulance in self.Ambulances:
            Ambulance.TimeTick()

            if(not Ambulance.Transporting):
                DeletingAmbulances.insert(0, Ambulance)
                self.FinishedAmbulances.append(Ambulance)
        
        for Ambulance in DeletingAmbulances:
            self.Ambulances.remove(Ambulance)

        for Hospital in self.Hospitals:
            Hospital.TimeTick()

        DeletingPatients = []

        for Patient in self.Patients:
            Patient.TimeTick()

            if(not Patient.NeedTreatment):
                DeletingPatients.insert(0, Patient)
                self.FinishedPatients.append(Patient)

        for Patient in DeletingPatients:
            self.Patients.remove(Patient)

    def SendAmbulance(self, Amb : Ambulance, Hospital : Hospital):
        Amb.SetDestination(Hospital)
    
    def SendAmbulances(self, ActionList):
        for Amb, Hos in ActionList:
            self.SendAmbulance(Amb, Hos)

    def GetPossibleActions(self):
        PossibleActions = []

        FreeAmbulances = [Ambulance for Ambulance in self.Ambulances if Ambulance.DestinationHospital is None]
        if(len(FreeAmbulances) == 0):
            return [None]

        HospitalOptions = self.Hospitals
        AllAssignments = product(HospitalOptions, repeat=len(FreeAmbulances))

        for Assignment in AllAssignments:
            Skip = False
            Action = []

            # Keep already assigned ambulances fixed
            for Ambulance in self.Ambulances:
                if Ambulance.DestinationHospital is not None:
                    Action.append((Ambulance, Ambulance.DestinationHospital))

            # Add new assignments
            for Ambulance, Hospital in zip(FreeAmbulances, Assignment):
                if(Hospital.CodeYellow):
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

    def __str__(self):
        S = f"------------------------\nState at Time {self.Time}:\n\nAmbulances:\n"
        for Ambulance in self.Ambulances:
            S += str(Ambulance)
            S += "\n"
        S += "\nFinished Ambulances:\n"

        for Ambulance in self.FinishedAmbulances:
            S += str(Ambulance)
            S += "\n"
        S += "\nPatients:\n"

        for Patient in self.Patients:
            S += str(Patient)
            S += "\n"
        S += "\nFinished Patients:\n"

        for Patient in self.FinishedPatients:
            S += str(Patient)
            S += "\n"
        S += "\nHospitals:\n"

        for Hospital in self.Hospitals:
            S += str(Hospital)
            S += "\n"
        S += "------------------------"
        
        return S

    def Copy(self):
        CloneState = State([Patient.Copy() for Patient in self.Patients], 
                           [Hospital.Copy() for Hospital in self.Hospitals],
                           [Patient.Copy() for Patient in self.FinishedPatients], 
                           [Ambulance.Copy() for Ambulance in self.Ambulances], 
                           [Ambulance.Copy() for Ambulance in self.FinishedAmbulances],
                           copy.deepcopy(self.DisasterFrequencyLevel), 
                           copy.deepcopy(self.Time), 
                           self.IDGenerator.Copy())
        return CloneState