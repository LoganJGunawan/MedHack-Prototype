import Patient
import Ambulance
import random
from IDGenerator import IDGenerator

from Hospital import Hospital
from Coord import Coord

class State:
    # DisasterFrequencyLevel:
    # 1 - Very Low Disaster Frequencies
    # 2 - Low Disaster Frequencies
    # 3 - Medium Disaster Frequencies
    # 4 - High Disaster Frequency
    # 5 - Extreme Disaster Frequency
    def __init__(self, DisasterFrequencyLevel : int = 3):
        self.IDGenerator = IDGenerator()
        self.Patients = []
        self.Hospitals = [
            Hospital(200, Coord(2,5), 90, 12, True, True, True),
            Hospital(201, Coord(5,8), 50, 10, False, True, True),
            Hospital(202, Coord(12,12), 20, 4, False, False, False)
        ]
        self.FinishedPatients = []
        self.Ambulances = []
        self.Time = 0
        self.DisasterFrequencyLevel = DisasterFrequencyLevel

    """def __init__(self, Patients, Hospitals, FinishedPatients, Ambulances, DisasterFrequencyLevel):
        self.Patients = Patients
        self.Hospitals = Hospitals
        self.FinishedPatients = FinishedPatients
        self.Ambulances = Ambulances"""

    def TimeTick(self):
        self.Time += 1
        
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

        for Ambulance in self.Ambulances:
            Ambulance.TimeTick()

    def FindAmbulance(self, AmbulanceID : int):
        for Ambulance in self.Ambulances:
            if(Ambulance.ID == AmbulanceID):
                return Ambulance
        
        return None

    def SendAmbulance(self, AmbulanceID : int, Hospital : Hospital):
        Ambulance = self.FindAmbulance(AmbulanceID)
        Ambulance.SetDestination(Hospital)
    
    def Clone(self):
        CloneState = State(self.Patients, self.Hospitals,
                           self.FinishedPatients, self.Ambulances, self.DisasterFrequencyLevel)
        return CloneState