import Coord
import Patient
import Hospital
import copy

class Ambulance:
    def __init__(self, ID: int, 
                 Patient : Patient,
                 DestinationHospital = None,
                 Location = None,
                 UnitVector = None,
                 ApproachingHospital = False,
                 Transporting = True):
        self.ID = ID
        self.DestinationHospital = DestinationHospital
        self.Patient = Patient
        
        if(Location is None):
            self.Location = Patient.Location
        else:
            self.Location = Location
        
        self.UnitVector = UnitVector
        self.ApproachingHospital = ApproachingHospital
        self.Transporting = Transporting

    def SetDestination(self, Hospital : Hospital):
        self.DestinationHospital = Hospital
        self.UnitVector = (self.DestinationHospital.Location - self.Location).UnitVector()
        self.ApproachingHospital = self.Location.DistanceTo(self.DestinationHospital.Location) <= 1

    def TimeTick(self):
        if(self.DestinationHospital is None):
            return

        if(self.ApproachingHospital):
            Success = self.DestinationHospital.AdministerPatient(self.Patient)
            if Success:
                self.Transporting = None
            else:
                self.DestinationHospital = None
        else:
            self.Location = self.Location + self.UnitVector
            self.Patient.Location = self.Location
            self.ApproachingHospital = self.Location.DistanceTo(self.DestinationHospital.Location) <= 1

    def __str__(self):
        String = f"Ambulance {self.ID} currently at ({self.Location.X}, {self.Location.Y}) carrying {self.Patient.ID} "
        if self.DestinationHospital is not None:
            String += f"to {self.DestinationHospital.ID}."
        else:
            String += f"to (NO CURRENT DESTINATION)"
        return String
    
    def Copy(self):
        return Ambulance(copy.deepcopy(self.ID),
                         self.Patient.Copy(),
                         self.DestinationHospital.Copy() if self.DestinationHospital is not None else None,
                         self.Location.Copy(),
                         self.UnitVector.Copy() if self.UnitVector is not None else None,
                         copy.deepcopy(self.ApproachingHospital),
                         copy.deepcopy(self.Transporting))