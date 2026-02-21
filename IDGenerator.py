class IDGenerator:
    def __init__(self):
        self.AmbulanceCount = 0
        self.PatientCount = 0

    def NextAmbulance(self):
        self.AmbulanceCount = self.AmbulanceCount + 1
        return self.AmbulanceCount + 5000

    def NextPatient(self):
        self.PatientCount = self.PatientCount + 1
        return self.PatientCount