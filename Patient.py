import Coord
import random
import copy

class Patient:
    DEATHTHRESHOLD = 30 # Number of Time units that a Patient can stay without being treated when at Severity 5
    SeededGenerator = None
    UnseededGenerator = None

    def __init__(self, ID : int, 
                 Location : Coord, 
                 SeverityLevel: int, 
                 FacilityANeeded : bool, 
                 FacilityBNeeded : bool, 
                 FacilityCNeeded : bool,
                 TimeWithoutTreatment = 0,
                 NeedTreatment = True,
                 Alive = True,
                 Administered = False,
                 Seed = None,
                 SeededGeneratorState = None):
        self.ID = ID
        self.SeverityLevel = SeverityLevel # assume that 1 is least severe and 5 is most
        self.Location = Location
        self.FacilityA = FacilityANeeded
        self.FacilityB = FacilityBNeeded
        self.FacilityC = FacilityCNeeded
        self.TimeWithoutTreatment = TimeWithoutTreatment
        self.NeedTreatment = NeedTreatment
        self.Alive = Alive
        self.Administered = Administered

        self.UnseededGenerator = random.Random()

        if Seed is not None:
            self.SeededGenerator = random.Random(Seed)
        else:
            self.SeededGenerator = random.Random()
        
        if SeededGeneratorState is not None:
            self.SeededGenerator.setstate(SeededGeneratorState)
    
    def MutationChance(self, Seeded = False):
        if not self.FacilityA and not self.FacilityB and not self.FacilityC:
            if Seeded:
                if self.SeededGenerator.randint(1,15) == 1:
                    RandFacility = self.SeededGenerator.randint(1,3)
                    if RandFacility == 1:
                        self.FacilityA = True
                    elif RandFacility == 2:
                        self.FacilityB = True
                    else:
                        self.FacilityC = True
            else:
                if self.UnseededGenerator.randint(1,15) == 1:
                    RandFacility = self.UnseededGenerator.randint(1,3)
                    if RandFacility == 1:
                        self.FacilityA = True
                    elif RandFacility == 2:
                        self.FacilityB = True
                    else:
                        self.FacilityC = True

    def __lt__(self, P):
        if not isinstance(P, Patient):
            return NotImplemented
        
        return self.ID < P.ID

    # ui: TimeUpdate -> TimeTick
    def TimeTick(self):
        self.TimeWithoutTreatment = self.TimeWithoutTreatment + 1
        if(self.SeverityLevel == 5 and 
           self.TimeWithoutTreatment > self.DEATHTHRESHOLD):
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
        self.NeedTreatment = False
        self.Alive = False

    def Copy(self):
        return Patient(copy.deepcopy(self.ID),
                       self.Location.Copy(),
                       copy.deepcopy(self.SeverityLevel),
                       copy.deepcopy(self.FacilityA),
                       copy.deepcopy(self.FacilityB),
                       copy.deepcopy(self.FacilityC),
                       copy.deepcopy(self.TimeWithoutTreatment),
                       copy.deepcopy(self.NeedTreatment),
                       copy.deepcopy(self.Alive),
                       copy.deepcopy(self.Administered),
                       None,
                       self.SeededGenerator.getstate())
    
    def Finish(self): # execute when the patient is already treated
        self.NeedTreatment = False