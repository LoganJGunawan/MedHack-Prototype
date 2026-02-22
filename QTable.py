class QTable:
    def __init__(self):
        self.QTable = {}
    
    def Access(self, State, Action):
        print((State, Action))
        if (State, Action) not in self.QTable:
            return 0
        return self.QTable[(State, Action)]
    
    def Add(self, State, Action, Delta):
        self.QTable[(State, Action)] = self.Access(State, Action) + Delta