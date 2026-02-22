import Patient
import Ambulance
import random
from IDGenerator import IDGenerator

from Hospital import Hospital
from Coord import Coord

from itertools import product

class State:
    # DisasterFrequencyLevel:
    # 1 - Very Low Disaster Frequencies
    # 2 - Low Disaster Frequencies
    # 3 - Medium Disaster Frequencies
    # 4 - High Disaster Frequency
    # 5 - Extreme Disaster Frequency
    def __init__(self, DisasterFrequencyLevel : int = 3):
        self.IDGenerator = IDGenerator.IDGenerator()
        self.Patients = []
        self.Hospitals = [
            Hospital.Hospital(200, Coord.Coord(2,5), 90, 12, True, True, True),
            Hospital.Hospital(201, Coord.Coord(5,8), 50, 10, False, True, True),
            Hospital.Hospital(202, Coord.Coord(12,12), 20, 4, False, False, False)
        ]
        self.FinishedPatients = []
        self.Ambulances = []
        self.Time = 0
        self.DisasterFrequencyLevel = DisasterFrequencyLevel

    """
    def __init__(self, Patients, Hospitals, FinishedPatients, Ambulances, DisasterFrequencyLevel):
        self.Patients = Patients
        self.Hospitals = Hospitals
        self.FinishedPatients = FinishedPatients
        self.Ambulances = Ambulances
        self.DisasterFrequencyLevel = DisasterFrequencyLevel
    """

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
        self.SpawnEmergency()

        #for Ambulance in self.Ambulances:
        #    Ambulance.TimeTick()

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
        S = "State:\n"
        for Ambulance in self.Ambulances:
            S += str(Ambulance)
            S += "\n"
        
        return S

    def Clone(self):
        CloneState = State(self.Patients, self.Hospitals,
                           self.FinishedPatients, self.Ambulances, self.DisasterFrequencyLevel)
        return CloneState