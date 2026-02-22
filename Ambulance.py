import Coord
import Patient
import Hospital

class Ambulance:
    def __init__(self, ID: int, Patient : Patient):
        self.ID = ID
        self.DestinationHospital = None
        self.Patient = Patient
        self.Location = Patient.Location
        self.UnitVector = None
        self.ApproachingHospital = False

    def SetDestination(self, Hospital : Hospital):
        self.DestinationHospital = Hospital
        self.UnitVector = (self.DestinationHospital.Coordinate - self.Location).UnitVector()
        self.ApproachingHospital = self.Location.DistanceTo(self.DestinationHospital.Coordinate) <= 1

    def TimeTick(self):
        self.Patient.TimeTick()
        
        if(self.ApproachingHospital):
            self.DestinationHospital.AdministerPatient(self.Patient)
        else:
            self.Location = self.Location + self.UnitVector
            self.ApproachingHospital = self.Location.DistanceTo(self.DestinationHospital.Coordinate) <= 1

    def __str__(self):
        String = f"Ambulance {self.ID} currently at ({self.Location.X}, {self.Location.Y}) carrying {str(self.Patient)} "
        if self.DestinationHospital is not None:
            String += f"to {self.DestinationHospital.ID}."
        else:
            String += f"to (NO CURRENT DESTINATION)"
        return String

    def Finish(self):
        print("Finished")