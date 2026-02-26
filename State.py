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
    Seed = 1

    # Short Term Reward Weights
    AMBULANCEDISTANCEREWARD = 2

    SEEDED = False
    
    # Long Term Reward Weights
    PATIENTFINISHEDDISPATCHINGREWARD = 2
    PATIENTFINISHEDTREATINGREWARD = 25
    PATIENTTREATMENTTIME = 20
    PATIENTDEATHPENALTY = -50
    PATIENTWAITINGPENALTY = -2
    HOSPITALBACKLOGPENALTY = -10
    CODEYELLOWPENALTY = -15

    MAXLENGTH = 36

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
                 SeededGeneratorState = None,
                 Seeded = True):
        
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
            self.Seed = Seed
            self.SeededGenerator = random.Random(Seed)
        else:
            self.SeededGenerator = random.Random()
        
        if SeededGeneratorState is not None:
            self.SeededGenerator.setstate(SeededGeneratorState)
        
        self.SEEDED = Seeded
        
        if(Hospitals is None):
            self.Hospitals = [Hospital.Hospital(200, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 30, True, True, True, self.SeededGenerator.randint(3,7), Seed = self.Seed),
                              Hospital.Hospital(201, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 60, False, False, False, self.SeededGenerator.randint(3,7), Seed = self.Seed),
                              Hospital.Hospital(202, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 40, True, False, True, self.SeededGenerator.randint(3,7), Seed = self.Seed),
                              Hospital.Hospital(203, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 50, False, True, True, self.SeededGenerator.randint(3,7), Seed = self.Seed),
                              Hospital.Hospital(204, Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH), self.SeededGenerator.randint(1, self.MAXLENGTH)), 20, False, True, False, self.SeededGenerator.randint(3,7), Seed = self.Seed)]
        else:
            self.Hospitals = Hospitals[:]

    def GetLongTermReward(self):
        LongTermReward = 0

        for Patient in self.Patients:
            # For every patient awaiting treatment, apply a penalty for however long they waited
            # scaled by severity level
            LongTermReward += (Patient.TimeWithoutTreatment * 
                               self.PATIENTWAITINGPENALTY * 
                               Patient.SeverityLevel)
            if(Patient.Administered):
                LongTermReward += Patient.SeverityLevel * self.PATIENTFINISHEDDISPATCHINGREWARD

        for Patient in self.FinishedPatients:
            if(Patient.Alive):
                LongTermReward += self.PATIENTTREATMENTTIME * Patient.SeverityLevel / Patient.TimeWithoutTreatment
                LongTermReward += self.PATIENTFINISHEDTREATINGREWARD
            else:
                LongTermReward += self.PATIENTDEATHPENALTY

        for Hospital in self.Hospitals:
            if Hospital.CodeYellow:
                LongTermReward += self.CODEYELLOWPENALTY
            
            LongTermReward += self.HOSPITALBACKLOGPENALTY * Hospital.MedianAdmissionTime * len(Hospital.PatientWaitingRoom)

        return LongTermReward

    def GetFutureState(self, TimeSkip = 10):
        self.ToggleSeeded()
        
        for i in range(TimeSkip):
            self.TimeTick()

            PossibleActions = self.GetPossibleActions()
            if(len(PossibleActions) > 0):
                self.SendAmbulances(PossibleActions[random.randint(0,len(PossibleActions) - 1)])
                
        self.ToggleSeeded()
    
    def GetShortTermReward(self, ActionList):
        ShortTermReward = 0
        
        for Ambulance, Hospital in ActionList:
            ShortTermReward += self.AMBULANCEDISTANCEREWARD * 1/(Ambulance.Location.DistanceTo(Hospital.Location)+1)

        return ShortTermReward

    def SpawnEmergency(self):
        RNG = self.SeededGenerator.randint(1,100)
        Threshold = 10 * self.DisasterFrequencyLevel
        if(RNG <= Threshold):
            # Spawn a new emergency
            FacilityNeeded = self.SeededGenerator.randint(1,30) if self.SEEDED else self.UnseededGenerator.randint(1,6)
            NewPatient = Patient.Patient(self.IDGenerator.NextPatient(), 
                                        Coord.Coord(self.SeededGenerator.randint(1, self.MAXLENGTH) if self.SEEDED else self.UnseededGenerator.randint(1, self.MAXLENGTH), 
                                                    self.SeededGenerator.randint(1, self.MAXLENGTH) if self.SEEDED else self.UnseededGenerator.randint(1, self.MAXLENGTH)),
                                        self.SeededGenerator.randint(1,5) if self.SEEDED else self.UnseededGenerator.randint(1,5), 
                                            FacilityNeeded == 1,
                                            FacilityNeeded == 2, 
                                            FacilityNeeded == 3,
                                            Seed = self.Seed)
            
            self.Patients.append(NewPatient)
            
            # Set an ambulance to pick up this Patient
            Amb = Ambulance.Ambulance(self.IDGenerator.NextAmbulance(), NewPatient)
            self.Ambulances.append(Amb)

    def ClosestValidHospital(self, Patient):
        ClosestDistance = None
        ClosestHospital = None

        for Hospital in self.Hospitals:
            if Hospital.CodeYellow and Patient.SeverityLevel < 5:
                continue

            if Patient.FacilityA and not Hospital.FacilityA:
                continue

            if Patient.FacilityB and not Hospital.FacilityB:
                continue

            if Patient.FacilityC and not Hospital.FacilityC:
                continue

            Distance = Patient.Location.DistanceTo(Hospital.Location)
            if ClosestDistance == None or Distance < ClosestDistance:
                ClosestDistance = Distance
                ClosestHospital = Hospital
        
        return ClosestHospital

    def TimeTick(self, Tick = 1):
        for i in range(Tick):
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

    def ToggleSeeded(self):
        self.SEEDED = not self.SEEDED
        
        for Hospital in self.Hospitals:
            Hospital.SEEDED = not Hospital.SEEDED
    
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
                           copy.deepcopy(self.Seed),
                           self.SeededGenerator.getstate(),
                           copy.deepcopy(self.SEEDED))
        return CloneState
    
    def __hash__(self):
        # Create a tuple of hashable representations of key state elements
        patients_tuple = tuple(
            (p.ID, p.SeverityLevel, p.Location.X, p.Location.Y, 
            p.FacilityA, p.FacilityB, p.FacilityC, p.TimeWithoutTreatment)
            for p in sorted(self.Patients, key=lambda x: x.ID)
        )
        
        ambulances_tuple = tuple(
            (a.ID, a.Transporting, a.Patient.ID,
            a.Location.X, a.Location.Y,
            a.DestinationHospital.ID if a.DestinationHospital else None)
            for a in sorted(self.Ambulances, key=lambda x: x.ID)
        )
        
        hospitals_tuple = tuple(
            (h.ID, h.CodeYellow, len(h.PatientWaitingRoom))
            for h in sorted(self.Hospitals, key=lambda x: x.ID)
        )
        
        return hash((patients_tuple, ambulances_tuple, hospitals_tuple, self.Time))


def __eq__(self, other):
    if not isinstance(other, State):
        return False
    
    if self.Time != other.Time:
        return False
    
    if len(self.Patients) != len(other.Patients) or len(self.Ambulances) != len(other.Ambulances):
        return False
    
    # Compare patients by ID
    self_patients = sorted(self.Patients, key=lambda x: x.ID)
    other_patients = sorted(other.Patients, key=lambda x: x.ID)
    
    for sp, op in zip(self_patients, other_patients):
        if (sp.ID != op.ID or sp.SeverityLevel != op.SeverityLevel or
            sp.Location.X != op.Location.X or sp.Location.Y != op.Location.Y or
            sp.FacilityA != op.FacilityA or sp.FacilityB != op.FacilityB or sp.FacilityC != op.FacilityC or
            sp.TimeWithoutTreatment != op.TimeWithoutTreatment):
            return False
    
    # Compare ambulances by ID
    self_ambulances = sorted(self.Ambulances, key=lambda x: x.ID)
    other_ambulances = sorted(other.Ambulances, key=lambda x: x.ID)
    
    for sa, oa in zip(self_ambulances, other_ambulances):
        if (sa.ID != oa.ID or sa.Transporting != oa.Transporting or
            (sa.Patient.ID if sa.Patient else None) != (oa.Patient.ID if oa.Patient else None) or
            sa.CurrentLocation.X != oa.CurrentLocation.X or sa.CurrentLocation.Y != oa.CurrentLocation.Y or
            (sa.DestinationHospital.ID if sa.DestinationHospital else None) != (oa.DestinationHospital.ID if oa.DestinationHospital else None)):
            return False
    
    # Compare hospital states
    self_hospitals = sorted(self.Hospitals, key=lambda x: x.ID)
    other_hospitals = sorted(other.Hospitals, key=lambda x: x.ID)
    
    for sh, oh in zip(self_hospitals, other_hospitals):
        if (sh.ID != oh.ID or sh.CodeYellow != oh.CodeYellow or
            len(sh.PatientWaitingRoom) != len(oh.PatientWaitingRoom)):
            return False
    
    return True