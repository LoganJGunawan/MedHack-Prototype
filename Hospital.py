import Patient

class Hospital:
    def __init__(self, ID, Coord, BedCapacity, NumDoctors, 
                 FacilityAAvailable, FacilityBAvailable, FacilityCAvailable):
        self.ID = ID
        self.Coordinate = Coord
        self.BedCapacity = BedCapacity
        self.BedsTaken = 0
        self.CodeYellow = False
        self.NumDoctors = NumDoctors
        self.FacilityA = FacilityAAvailable
        self.FacilityB = FacilityBAvailable
        self.FacilityC = FacilityCAvailable
        
    # ui:
    def treatable(self, patient):
        if self.BedCapacity <= self.BedsTaken or \
            (patient.FacilityA and not self.FacilityA) or \
            (patient.FacilityB and not self.FacilityB) or \
            (patient.FacilityC and not self.FacilityC):
            return False
        
        return True
    
    def AdmitPatient(self, patient):
        if patient.Alive and patient.NeedTreatment and self.treatable(patient):
            self.BedsTaken += 1
        
        if self.Bedstaken >= self.BedCapacity:
            self.CodeYellow = True
            
    # TODO: treat patient