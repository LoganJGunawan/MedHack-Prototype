class HashableAction:
    def __init__(self, ActionList):
        self.ActionList = ActionList[:]
        self.ActionList.sort(key = lambda x: x[0])
        self.ActionList = tuple(self.ActionList)
    
    def __eq__(self, HA):
        if not isinstance(HA, HashableAction):
            return NotImplemented
        
        return HA.ActionList == self.ActionList
    
    def __hash__(self):
        return hash(self.ActionList)