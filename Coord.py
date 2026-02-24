import math

class Coord:
    def __init__(self, X : float, Y : float):
        self.X = X
        self.Y = Y
    
    def __sub__(self, C):
        if not isinstance(C, Coord):
            return NotImplemented
        
        return Coord(self.X - C.X, self.Y - C.Y)
    
    
    def __eq__(self, C):
        if not isinstance(C, Coord):
            return NotImplemented
        
        return self.X == C.X and self.Y == C.Y

    def __truediv__(self, Factor : float):
        return Coord(self.X/Factor, self.Y/Factor)

    def UnitVector(self):
        dist = self.DistanceTo(Coord(0,0))
        if dist == 0:
            return Coord(0, 0)
        return self / dist
    
    def __str__(self):
        return f"({self.X},{self.Y})"

    def DistanceTo(self, C):
        # Uses Euler Distance
        if not isinstance(C, Coord):
            return NotImplemented
        
        return math.sqrt((C.X - self.X)**2 + (C.Y - self.Y)**2)
    
    # method for ui
    def Copy(self):
        return Coord(self.X, self.Y)

    def __add__(self, C):
        if not isinstance(C, Coord):
            return NotImplemented
        
        return Coord(self.X + C.X, self.Y +  C.Y)