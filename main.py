#! /bin/env python3
import math, configparser, yaml, sys
import gi, requests, datetime, sched, time
from dateutil import parser
gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gtk, Gdk, GLib

from departure import Departure


departures = []


DEPARTURE_LIST_LENGTH = 20
TIMESPAN_DEPARTURES = 120
VGN_STATION_CODE = 0
TABLE_TITLE = "no"

TRAIN_SYMBOL = "Ø"
BUS_SYMBOL = "ø"

def update_departures():
    global departures

    new_departures = []

    for station in VGN_STATION_CODE:
        url = "https://start.vag.de/dm/api/v1/abfahrten/VGN/" + str(station) + "?timespan=" + str(TIMESPAN_DEPARTURES) + "&limitcount=" + str(DEPARTURE_LIST_LENGTH)
        response = requests.get(url)
        for a in response.json()["Abfahrten"]:
            new_departures.append(a)


    # sort new departures

    departures2 = []
    for departure in new_departures:
        #print(departure)
        d = Departure(departure["Linienname"], departure["Richtungstext"], departure["AbfahrtszeitSoll"], departure["AbfahrtszeitIst"], departure["Produkt"])
        departures2.append(d)

    # sort and take first x items
    departures2 = sorted(departures2, key=lambda x: x.departure_actual)[:DEPARTURE_LIST_LENGTH]


    departures = departures2
    return True



def generate_train_table():

    abfahrt = Gtk.Label(label="Abfahrt")
    linie = Gtk.Label(label="Linie")
    richtung = Gtk.Label(label="Richtung")
    title = Gtk.Label(label=TABLE_TITLE)
    title.set_css_classes(['station_title'])
    

    grid = Gtk.Grid()
    grid.attach(title,1,1,3,1)
    grid.attach(linie,1,2,1,1)
    grid.attach(richtung,2,2,1,1)
    grid.attach(abfahrt,3,2,1,1)


    departures_count = len(departures)
    if(departures_count > DEPARTURE_LIST_LENGTH): departures_count = DEPARTURE_LIST_LENGTH

    line = 3
    for departure in departures:

        # calculate departure in minutes
        now = datetime.datetime.now()
        actual_departure = parser.parse(departure.departure_actual)
        actual_departure = actual_departure.replace(tzinfo=None)
        planned_departure = parser.parse(departure.departure_planned)
        planned_departure = planned_departure.replace(tzinfo=None)

        if(actual_departure > now):
            time_to_departure = math.ceil((actual_departure - now).seconds / 60)
        else:
            time_to_departure = 0

        if(time_to_departure == 0):
            if(departure.transport_mode == "Bus"):
                time_to_departure = BUS_SYMBOL
            else:
                time_to_departure = TRAIN_SYMBOL
            
        l = Gtk.Label(label=departure.line)
        d = Gtk.Label(label=departure.direction)
        t = Gtk.Label(label=time_to_departure)

        d.set_xalign(0)
        l.set_xalign(1)
        t.set_xalign(0.9)

        d.set_css_classes(["direction"])
        l.set_css_classes(["line"])

        minutes_late = (actual_departure - planned_departure).seconds / 60

        if(minutes_late < 1):
            t.set_css_classes(['time_punctual'])
        elif(minutes_late < 5):
            t.set_css_classes(['time_late'])
        else:
            t.set_css_classes(['time_very_late'])


        grid.attach(l,1,line,1,1)
        grid.attach(d,2,line,1,1)
        grid.attach(t,3,line,1,1)

        line = line+1
    
    return grid


def redrawUI(window):

    now = datetime.datetime.now().strftime("%H:%M:%S")

    mainGrid = Gtk.Grid()

    timeLabel = Gtk.Label(label=now)
    trainTable = generate_train_table()

    mainGrid.attach(timeLabel,3,1,1,1)
    mainGrid.attach(trainTable,1,2,3,1)
    window.set_child(mainGrid)

    return True


def loadConfig():

    global VGN_STATION_CODE
    global TABLE_TITLE

    FILENAME = sys.argv[1]

    config = yaml.safe_load(open(FILENAME))

    VGN_STATION_CODE = config["VGN_STATION_CODE"]
    TABLE_TITLE = config["TABLE_TITLE"]


def on_activate(app):

    loadConfig()

    css_provider = Gtk.CssProvider()
    css_provider.load_from_path('style.css')
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)



    # real departures
    update_departures()

    # set UI
    window = Gtk.ApplicationWindow(application=app)
    redrawUI(window)
    window.present()

    
    GLib.timeout_add(1000, lambda: redrawUI(window))
    GLib.timeout_add(30000, lambda: update_departures())


    # style
    #css = '* { background-color: #f00; }'
    #css_provider = Gtk.CssProvider()
    #css_provider.load_from_data(css)
    #context = Gtk.StyleContext()
    #screen = Gdk.GdkDisplay.get_default()
    #context.add_provider_for_screen(screen, css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)



app = Gtk.Application(application_id='org.gtk.Example')
app.connect('activate', on_activate)
app.run(None)
