import math

class Coord:
    def __init__(self, X : float, Y : float):
        self.X = X
        self.Y = Y
    
    def __sub__(self, C : Coord):
        if not isinstance(C, Coord):
            return NotImplemented
        
        return Coord(self.X - C.X, self.Y - C.Y)
    
    
    def __eq__(self, C : Coord):
        if not isinstance(C, Coord):
            return NotImplemented
        
        return self.X == C.X and self.Y == C.Y

    def DistanceTo(self, C : Coord):
        # Uses Euler Distance
        if not isinstance(C, Coord):
            return NotImplemented
        
        return math.sqrt((Coord.X - self.X)**2 + (Coord.Y - self.Y)**2)