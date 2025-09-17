class Departure:

    line = ""
    direction = ""
    departure_planned = 0
    departure_actual = 0
    transport_mode = "" # UBahn, Tram, Bus, SBahn, RBahn


    def __init__(self, line, direction, departure_planned, departure_actual, transport_mode):
        self.line = line
        self.direction = direction
        self.departure_planned = departure_planned
        self.departure_actual = departure_actual
        self.transport_mode = transport_mode