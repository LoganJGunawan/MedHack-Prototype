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