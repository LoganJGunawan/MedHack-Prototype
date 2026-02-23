import HashableAction

class QTable:
    def __init__(self):
        self.QTable = {}
    
    def Access(self, State, Action):
        HashableActionList = self.ConvertActionList(Action)
        HA = HashableAction.HashableAction(HashableActionList)
        if (State, HA) not in self.QTable:
            return 0
        return self.QTable[(State, HA)]
    
    def Add(self, State, Action, Delta):
        HashableActionList = self.ConvertActionList(Action)
        HA = HashableAction.HashableAction(HashableActionList)
        self.QTable[(State, HA)] = self.Access(State, Action) + Delta
    
    def ConvertActionList(self, ActionList):
        HashableActionList = []
        for a,b in ActionList:
            HashableActionList.append((a.ID, b.ID))
        
        return HashableActionList