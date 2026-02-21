import Coord

class Patient:
    DEATHTHRESHOLD = 20 # Number of Time units that a Patient can stay without being treated when at Severity 5

    def __init__(self, ID : int, Location : Coord, SeverityLevel: int, FacilityANeeded : bool, 
                 FacilityBNeeded : bool, FacilityCNeeded : bool):
        self.ID = ID
        self.SeverityLevel = SeverityLevel
        self.Location = Location
        self.FacilityA = FacilityANeeded
        self.FacilityB = FacilityBNeeded
        self.FacilityC = FacilityCNeeded
        self.TimeWithoutTreatment = 0
        self.NeedTreatment = True
        self.Alive = True
    
    def TimeTick(self):
        # TODO: Add Mutation Chance, Chance that during transit the severity level increases
        self.TimeWithoutTreatment = self.TimeWithoutTreatment + 1
        if(self.TimeWithoutTreatment > self.DEATHTHRESHOLD):
            self.Die()

    def __str__(self):
        return f"{self.ID} FacilityANeeded: {self.FacilityA} FacilityBNeeded: {self.FacilityB} FacilityCNeeded: {self.FacilityC}"

    def Die(self):
        self.Alive = False
    
    def Finish(self):
        self.NeedTreatment = False