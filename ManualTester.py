import Hospital
import Coord
import Patient
import Ambulance
import State

if __name__ == "__main__":
    Sim = State.State()
    
    Sim.TimeTick()

    Sim2 = Sim.Copy()
    
    print(Sim)
    print(Sim2)
    
    PossibleActions = Sim.GetPossibleActions()
    for thing in PossibleActions:
        S = ""
        for Amb, Hos in thing:
            S += f"({Amb.ID}, {Hos.ID}), "
        print(S)

    print()
    Inp = int(input("Choose an action list to pursue: "))
    print()

    Sim.SendAmbulances(PossibleActions[Inp])
    
    print(Sim)
    print(Sim2)