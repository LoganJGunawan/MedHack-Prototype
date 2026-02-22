import Patient
import random
import copy

class Hospital:
    def __init__(self, 
                 ID, 
                 Coord, 
                 BedCapacity, 
                 NumDoctors, 
                 FacilityAAvailable, 
                 FacilityBAvailable, 
                 FacilityCAvailable, 
                 MedianAdmissionTime,
                 BedsTaken = 0,
                 CodeYellow = False,
                 PatientWaitingRoom = [],
                 PatientTreating = [],
                 CurrentPatientWaitingTime = 0):
        self.ID = ID
        self.Location = Coord
        self.BedCapacity = BedCapacity
        self.BedsTaken = BedsTaken
        self.CodeYellow = CodeYellow
        self.NumDoctors = NumDoctors
        self.FacilityA = FacilityAAvailable
        self.FacilityB = FacilityBAvailable
        self.FacilityC = FacilityCAvailable
        self.PatientWaitingRoom = PatientWaitingRoom[:]
        self.PatientTreating = PatientTreating[:]
        self.MedianAdmissionTime = MedianAdmissionTime
        self.CurrentPatientWaitingTime = CurrentPatientWaitingTime
    
    def Copy(self):
        return Hospital(copy.deepcopy(self.ID), 
                        copy.deepcopy(self.Location), 
                        copy.deepcopy(self.BedCapacity), 
                        copy.deepcopy(self.NumDoctors),
                        copy.deepcopy(self.FacilityA), 
                        copy.deepcopy(self.FacilityB), 
                        copy.deepcopy(self.FacilityC),
                        copy.deepcopy(self.MedianAdmissionTime),
                        copy.deepcopy(self.BedsTaken),
                        copy.deepcopy(self.CodeYellow),
                        [Patient.Copy() for Patient in self.PatientWaitingRoom],
                        [Patient.Copy() for Patient in self.PatientTreating],
                        copy.deepcopy(self.CurrentPatientWaitingTime))

    def AdministerPatient(self, Pat : Patient):
        self.BedsTaken = self.BedsTaken + 1
        self.PatientWaitingRoom.append(Pat)
        Pat.Administered = True
    
    def ChangeAdmissionTime(self):
        # TODO: Implement this
        RNG = random.randint(1,100)

    def TimeTick(self):
        self.ChangeAdmissionTime()

        if len(self.PatientWaitingRoom) > 0:
            self.CurrentPatientWaitingTime = self.CurrentPatientWaitingTime + 1
            if(self.CurrentPatientWaitingTime >= self.MedianAdmissionTime):
                self.PatientWaitingRoom[0].Finish()
                self.PatientTreating.append(self.PatientWaitingRoom.pop(0))
                self.CurrentPatientWaitingTime = 0
    
    def __str__(self):
        S = f"Hospital: {self.ID} at {self.Location} with ({self.BedsTaken}/{self.BedCapacity}) Beds, {self.NumDoctors} Doctors, {len(self.PatientWaitingRoom)} Patients Waiting and {self.MedianAdmissionTime} Median Admission Time"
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
