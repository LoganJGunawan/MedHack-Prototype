import Coord
import random

class Patient:
    DEATHTHRESHOLD = 20 # Number of Time units that a Patient can stay without being treated when at Severity 5

    def __init__(self, ID : int, Location : Coord, SeverityLevel: int, FacilityANeeded : bool, 
                 FacilityBNeeded : bool, FacilityCNeeded : bool):
        self.ID = ID
        self.SeverityLevel = SeverityLevel # assume that 1 is least severe and 5 is most
        self.Location = Location
        self.FacilityA = FacilityANeeded
        self.FacilityB = FacilityBNeeded
        self.FacilityC = FacilityCNeeded
        self.TimeWithoutTreatment = 0
        self.NeedTreatment = True
        self.Alive = True
    
    # ui: TimeUpdate -> TimeTick
    def TimeTick(self):
        # TODO: actual chances (assume to be 0.5 rn) of mutation 
        if (random.randint(0, 1) > 0.5 and self.SeverityLevel <= 5):
            self.SeverityLevel += 1
            
        self.TimeWithoutTreatment = self.TimeWithoutTreatment + 1
        if(self.TimeWithoutTreatment > self.DEATHTHRESHOLD):
            self.Die()

    def __str__(self):
        return f"{self.ID} FacilityANeeded: {self.FacilityA} FacilityBNeeded: {self.FacilityB} FacilityCNeeded: {self.FacilityC}"

    def Die(self):
        self.Alive = False
    
    def Finish(self): # execute when the patient is already treated
        self.NeedTreatment = False