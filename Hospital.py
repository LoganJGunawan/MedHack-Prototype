import Patient
import random
import copy
import heapq
import itertools

class Hospital:
    SeededGenerator = None
    UnseededGenerator = None
    Counter = None
    SEEDED = True

    def __init__(self, 
                 ID, 
                 Coord, 
                 BedCapacity, 
                 FacilityAAvailable, 
                 FacilityBAvailable, 
                 FacilityCAvailable, 
                 MedianAdmissionTime,
                 BedsTaken = 0,
                 CodeYellow = False,
                 PatientWaitingRoom = [],
                 PatientTreating = [],
                 CurrentPatientWaitingTime = 0,
                 Seed = None,
                 SeededGeneratorState = None,
                 Counter = None,
                 Seeded = True):
        self.ID = ID
        self.Location = Coord
        self.BedCapacity = BedCapacity
        self.BedsTaken = BedsTaken
        self.CodeYellow = CodeYellow
        self.FacilityA = FacilityAAvailable
        self.FacilityB = FacilityBAvailable
        self.FacilityC = FacilityCAvailable
        self.PatientWaitingRoom = PatientWaitingRoom[:]
        self.PatientTreating = PatientTreating[:]
        self.MedianAdmissionTime = MedianAdmissionTime
        self.CurrentPatientWaitingTime = CurrentPatientWaitingTime

        self.SEEDED = Seeded
        self.UnseededGenerator = random.Random()

        if Seed is not None:
            self.SeededGenerator = random.Random(Seed)
        else:
            self.SeededGenerator = random.Random()
        
        if SeededGeneratorState is not None:
            self.SeededGenerator.setstate(SeededGeneratorState)
        
        if Counter is not None:
            self.Counter = Counter
        else:
            self.Counter = itertools.count()
    
    def Copy(self):
        return Hospital(copy.deepcopy(self.ID), 
                        copy.deepcopy(self.Location), 
                        copy.deepcopy(self.BedCapacity), 
                        copy.deepcopy(self.FacilityA), 
                        copy.deepcopy(self.FacilityB), 
                        copy.deepcopy(self.FacilityC),
                        copy.deepcopy(self.MedianAdmissionTime),
                        copy.deepcopy(self.BedsTaken),
                        copy.deepcopy(self.CodeYellow),
                        [(SeverityLevel, Counter, Patient.Copy()) for SeverityLevel, Counter, Patient in self.PatientWaitingRoom],
                        [Patient.Copy() for Patient in self.PatientTreating],
                        copy.deepcopy(self.CurrentPatientWaitingTime),
                        None,
                        self.SeededGenerator.getstate(),
                        copy.deepcopy(self.Counter),
                        copy.deepcopy(self.SEEDED))

    def AdministerPatient(self, Pat : Patient):
        # Mutation Chance: when at the hospital and being triaged. The nurse might
        # determine a patient needed a specific facility
        Pat.MutationChance(self.SEEDED)

        if Pat.FacilityA and not self.FacilityA:
            return False
        
        if Pat.FacilityB and not self.FacilityB:
            return False
        
        if Pat.FacilityC and not self.FacilityC:
            return False

        heapq.heappush(self.PatientWaitingRoom, (-Pat.SeverityLevel, next(self.Counter), Pat))
        Pat.Administered = True
        return True
    
    def ChangeAdmissionTime(self):
        RNG = self.SeededGenerator.randint(1,30) * ((self.BedsTaken + 2) / (self.BedCapacity / 2))

        if RNG < 5:
            self.MedianAdmissionTime = max(3, self.MedianAdmissionTime - 2)
        elif RNG < 10:
            self.MedianAdmissionTime = max(3, self.MedianAdmissionTime - 1)
        elif RNG > 25:
            self.MedianAdmissionTime = min(15, self.MedianAdmissionTime + 2)
        elif RNG > 20:
            self.MedianAdmissionTime = min(15, self.MedianAdmissionTime + 1)
        
        if not self.CodeYellow:
            self.CodeYellow = self.MedianAdmissionTime > 13
        else:
            self.CodeYellow = self.MedianAdmissionTime < 10

    def TimeTick(self):
        self.ChangeAdmissionTime()

        if len(self.PatientWaitingRoom) > 0:
            self.CurrentPatientWaitingTime = self.CurrentPatientWaitingTime + 1
            if(self.CurrentPatientWaitingTime >= self.MedianAdmissionTime):
                Patient = heapq.heappop(self.PatientWaitingRoom)[2]
                Patient.Finish()
                self.BedsTaken += 1
                self.PatientTreating.append(Patient)
                self.CurrentPatientWaitingTime = 0
    
    def __str__(self):
        S = f"Hospital: {self.ID} at {self.Location} with ({self.BedsTaken}/{self.BedCapacity}) Beds, {len(self.PatientWaitingRoom)} Patients Waiting and {self.MedianAdmissionTime} Median Admission Time"
        if self.CodeYellow:
            S += " CODE YELLOW!!!"
        return S
        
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