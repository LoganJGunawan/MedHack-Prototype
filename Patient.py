import Coord
import random

class Patient:
    DEATHTHRESHOLD = 20 # Number of Time units that a Patient can stay without being treated when at Severity 5

    def __init__(self, ID : int, 
                 Location : Coord, 
                 SeverityLevel: int, 
                 FacilityANeeded : bool, 
                 FacilityBNeeded : bool, 
                 FacilityCNeeded : bool,
                 TimeWithoutTreatment = 0,
                 NeedTreatment = True,
                 Alive = True):
        self.ID = ID
        self.SeverityLevel = SeverityLevel # assume that 1 is least severe and 5 is most
        self.Location = Location
        self.FacilityA = FacilityANeeded
        self.FacilityB = FacilityBNeeded
        self.FacilityC = FacilityCNeeded
        self.TimeWithoutTreatment = TimeWithoutTreatment
        self.NeedTreatment = NeedTreatment
        self.Alive = Alive
    
    # ui: TimeUpdate -> TimeTick
    def TimeTick(self):
        # TODO: actual chances (assume to be 0.5 rn) of mutation 
        if (random.randint(0, 1) > 0.5 and self.SeverityLevel <= 5):
            self.SeverityLevel += 1
            
        self.TimeWithoutTreatment = self.TimeWithoutTreatment + 1
        if(self.TimeWithoutTreatment > self.DEATHTHRESHOLD):
            self.Die()

    def __str__(self):
        S = f"Patient: {self.ID} Severity Level: {self.SeverityLevel} "
        if(self.NeedTreatment):
            S += f"waiting {self.TimeWithoutTreatment} for treatment."

            if(self.FacilityA):
                S += " Needing FacilityA."
            
            if(self.FacilityB):
                S += " Needing FacilityB."

            if(self.FacilityC):
                S += " Needing FacilityC."
        else:
            if(self.Alive):
                S += f" treated after {self.TimeWithoutTreatment} time."
            else:
                S += f" DEAD."
        
        return S

    def Die(self):
        self.Alive = False

    def Copy(self):
        return Patient(self.ID,
                       self.Location.Copy(),
                       self.SeverityLevel,
                       self.FacilityA,
                       self.FacilityB,
                       self.FacilityC,
                       self.TimeWithoutTreatment,
                       self.NeedTreatment,
                       self.Alive)
    
    def Finish(self): # execute when the patient is already treated
        self.NeedTreatment = False