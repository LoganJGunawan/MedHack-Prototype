class Patient:
    def __init__(self, ID: int, SeverityLevel: int, FacilityANeeded : bool, 
                 FacilityBNeeded : bool, FacilityCNeeded : bool):
        self.ID = ID
        self.SeverityLevel = SeverityLevel
        self.FacilityA = FacilityANeeded
        self.FacilityB = FacilityBNeeded
        self.FacilityC = FacilityCNeeded