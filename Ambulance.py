import Coord
import Patient
import Hospital

class Ambulance:
    def __init__(self, ID: int, Patient : Patient,
                 Location : Hospital):
        self.ID = ID
        self.DestinationHospital = None
        self.Patient = Patient
        self.Location = Location
        self.EigenVector = None

    def SetDestination(self, Hospital : Hospital):
        self.DestinationHospital = Hospital
        self.EigenVector = (self.Destination - self.Location) / 5

    def TimeTick(self):
        self.Location = self.Location + self.EigenVector
        if(self.Location == self.DestinationHospital.Coordinate):
            self.DestinationHospital.AdministerPatient(self.Patient)
    
    def Finish(self):
        print("Finished")