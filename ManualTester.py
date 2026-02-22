import Hospital
import Coord
import Patient
import Ambulance
import State

if __name__ == "__main__":
    Sim = State.State()
    
    Sim.TimeTick()
    Sim.TimeTick()
    Sim.TimeTick()
    Sim.TimeTick()
    
    print(Sim)
    
    PossibleActions = Sim.GetPossibleActions()
    if PossibleActions is not None:
        for thing in PossibleActions:
            if thing is None:
                continue

            CloneSim = Sim.Copy()
            S = ""
            for Amb, Hos in thing:
                S += f"({Amb.ID}, {Hos.ID}), "

            CloneSim.SendAmbulances(thing)
            CloneSim.GetFutureState()

            S += f"Short Term Reward: {Sim.GetShortTermReward(thing)} Long Term Reward: {CloneSim.GetLongTermReward()}"
            print(S)

    print()
    Inp = int(input("Choose an action list to pursue: "))
    print()

    Sim.SendAmbulances(PossibleActions[Inp])
    
    for i in range(20):
        Sim.TimeTick()
        print(Sim)