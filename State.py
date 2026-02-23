import Patient
import Ambulance
import random
import IDGenerator

import Hospital
import Coord

from itertools import product
import copy

class State:
    # RNG Generators
    SeededGenerator = None
    UnseededGenerator = None

    # Short Term Reward Weights
    AMBULANCEDISTANCEREWARD = 3

    # Long Term Reward Weights
    PATIENTFINISHEDDISPATCHINGREWARD = 10
    PATIENTFINISHEDTREATINGREWARD = 50
    PATIENTDEATHPENALTY = -100
    PATIENTWAITINGPENALTY = -5
    HOSPITALBACKLOGPENALTY = -0.1
    CODEYELLOWPENALTY = -40

    MAXLENGTH = 50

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
                 IDGen = None,
                 Seed = None,
                 SeededGeneratorState = None):
        
        if(IDGen is None):
            self.IDGenerator = IDGenerator.IDGenerator()
        else:
            self.IDGenerator = IDGen

        self.Patients = Patients[:]
        
        self.FinishedPatients = FinishedPatients[:]
        self.Ambulances = Ambulances[:]
        self.FinishedAmbulances = FinishedAmbulances[:]
        self.DisasterFrequencyLevel = DisasterFrequencyLevel
        self.Time = Time

        self.UnseededGenerator = random.Random()

        if Seed is not None:
            self.SeededGenerator = random.Random(Seed)
        else:
            self.SeededGenerator = random.Random()
        
        if SeededGeneratorState is not None:
            self.SeededGenerator.setstate(SeededGeneratorState)
        
        if(Hospitals is None):
            self.Hospitals = [Hospital.Hospital(200, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 30, True, True, True, self.SeededGenerator.randint(3,7)),
                              Hospital.Hospital(200, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 60, False, False, False, self.SeededGenerator.randint(3,7)),
                              Hospital.Hospital(200, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 40, True, False, True, self.SeededGenerator.randint(3,7)),
                              Hospital.Hospital(201, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 50, False, True, True, self.SeededGenerator.randint(3,7)),
                              Hospital.Hospital(202, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 20, False, True, False, self.SeededGenerator.randint(3,7))]
        else:
            self.Hospitals = Hospitals[:]

    def GetLongTermReward(self):
        LongTermReward = 0

        for Patient in self.Patients:
            LongTermReward += Patient.TimeWithoutTreatment * self.PATIENTWAITINGPENALTY * Patient.SeverityLevel
            if(Patient.Administered):
                LongTermReward += Patient.SeverityLevel * self.PATIENTFINISHEDDISPATCHINGREWARD

        for Patient in self.FinishedPatients:
            if(Patient.Alive):
                LongTermReward += Patient.TimeWithoutTreatment / Patient.SeverityLevel
                LongTermReward += self.PATIENTFINISHEDTREATINGREWARD
            else:
                LongTermReward += self.PATIENTDEATHPENALTY

        for Hospital in self.Hospitals:
            if Hospital.CodeYellow:
                LongTermReward += self.CODEYELLOWPENALTY
            
            LongTermReward += self.HOSPITALBACKLOGPENALTY * Hospital.MedianAdmissionTime * len(Hospital.PatientWaitingRoom)

        return LongTermReward

    def GetFutureState(self, TimeSkip = 10):
        for i in range(TimeSkip):
            self.TimeTick(Seeded = False)

            PossibleActions = self.GetPossibleActions()
            if(len(PossibleActions) > 0):
                self.SendAmbulances(PossibleActions[random.randint(0,len(PossibleActions) - 1)])

    def SpawnEmergency(self, Seeded = True):
        RNG = self.SeededGenerator.randint(1,100)
        Threshold = 10 * self.DisasterFrequencyLevel
        if(RNG <= Threshold):
            # Spawn a new emergency
            FacilityNeeded = self.SeededGenerator.randint(1,30) if Seeded else self.UnseededGenerator.randint(1,6)
            NewPatient = Patient.Patient(self.IDGenerator.NextPatient(), 
                                        Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH) if Seeded else self.UnseededGenerator.randint(1, self.MAXLENGTH), 
                                                    self.SeededGenerator.randint(1, self.MAXLENGTH) if Seeded else self.UnseededGenerator.randint(1, self.MAXLENGTH)),
                                        self.SeededGenerator.randint(1,5) if Seeded else self.UnseededGenerator.randint(1,5), 
                                            FacilityNeeded == 1,
                                            FacilityNeeded == 2, 
                                            FacilityNeeded == 3)
            
            self.Patients.append(NewPatient)
            
            # Set an ambulance to pick up this Patient
            Amb = Ambulance.Ambulance(self.IDGenerator.NextAmbulance(), NewPatient)
            self.Ambulances.append(Amb)

    def ClosestValidHospital(self, Patient):
        ClosestDistance = None
        ClosestHospital = None

        for Hospital in self.Hospitals:
            if Patient.FacilityA and not Hospital.FacilityA:
                continue

            if Patient.FacilityB and not Hospital.FacilityB:
                continue

            if Patient.FacilityC and not Hospital.FacilityC:
                continue

            Distance = Patient.Location.DistanceTo(Hospital)
            if ClosestDistance == None or Distance < ClosestDistance:
                ClosestDistance = Distance
                ClosestHospital = Hospital
        
        return ClosestHospital

    def TimeTick(self, Tick = 1, Seeded = True):
        for i in range(Tick):
            self.Time = self.Time + 1

            self.SpawnEmergency(Seeded)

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
        if(ActionList is None):
            return
        
        for Amb, Hos in ActionList:
            self.SendAmbulance(Amb, Hos)

    def GetPossibleActions(self):
        PossibleActions = []

        FreeAmbulances = [Ambulance for Ambulance in self.Ambulances if Ambulance.DestinationHospital is None]
        if(len(FreeAmbulances) == 0):
            return PossibleActions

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
                           self.IDGenerator.Copy(),
                           None,
                           self.SeededGenerator.getstate())
        return CloneState