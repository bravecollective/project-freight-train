import time
import json
import traceback

from datetime import datetime, timezone

import mysql.connector as DatabaseConnector

from OverhaulConfig import Config
import SDE

language = "en"
# No I am not going to add a Pip dependency or dedicated algorithm just to generate planet numbers in FC's preferred format
romanNumerals = [
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", 
    "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", 
    "XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI", "XXVII", "XXVIII", "XXIX", "XXX", 
    "XXXI", "XXXII", "XXXIII", "XXXIV", "XXXV", "XXXVI", "XXXVII", "XXXVIII", "XXXIX", "XL", 
    "XLI", "XLII", "XLIII", "XLIV", "XLV", "XLVI", "XLVII", "XLVIII", "XLIX", "L", 
    "LI", "LII", "LIII", "LIV", "LV", "LVI", "LVII", "LVIII", "LIX", "LX", 
    "LXI", "LXII", "LXIII", "LXIV", "LXV", "LXVI", "LXVII", "LXVIII", "LXIX", "LXX", 
    "LXXI", "LXXII", "LXXIII", "LXXIV", "LXXV", "LXXVI", "LXXVII", "LXXVIII", "LXXIX", "LXXX", 
    "LXXXI", "LXXXII", "LXXXIII", "LXXXIV", "LXXXV", "LXXXVI", "LXXXVII", "LXXXVIII", "LXXXIX", "XC", 
    "XCI", "XCII", "XCIII", "XCIV", "XCV", "XCVI", "XCVII", "XCVIII", "XCIX", "C"
]
systems = {}
regions = {}
constellations = {}
stargates = {}
npcCorporations = {}
stationOperations = {}
planets = {}
moons = {}
stations = {}

configVariables = Config()

def getTimeMark():

        currentTime = datetime.now(timezone.utc)
        return currentTime.strftime("%d %B, %Y - %H:%M:%S EVE")

def makeLogEntry(passedDatabase, logType, logStatement):

    loggingCursor = passedDatabase.cursor(buffered=True)

    logInsert = "INSERT INTO logs (timestamp, type, actor, details) VALUES (%s, %s, %s, %s)"
    loggingCursor.execute(logInsert, (int(time.time()), logType, "[Geography Mapper]", logStatement))
    passedDatabase.commit()

    loggingCursor.close()

print("[{Time}] Starting Update...\n".format(Time=getTimeMark()))

sq1Database = DatabaseConnector.connect(
    user=configVariables.database.username,
    password=configVariables.database.password,
    host=configVariables.database.server,
    port=int(configVariables.database.port),
    database=configVariables.database.name
)

try:

    SDEHandler = SDE.Handler(
        sq1Database,
        configVariables.versioning,
        False
    )

    print("[{Time}] Getting Systems...\n".format(Time=getTimeMark()))

    systemsCall = SDEHandler.call(table="mapSolarSystems", extension=".jsonl", retries=1)

    if systemsCall["Success"]:

        for eachSystem in systemsCall["Data"]:

            systems[eachSystem["solarSystemID"]] = eachSystem
            systems[eachSystem["solarSystemID"]]["name"] = eachSystem["name"][language]

    else:
         
        raise Exception("Failed to get list of systems.")

    # Memory cleanup
    del systemsCall

    print("[{Time}] Getting Regions...\n".format(Time=getTimeMark()))

    regionsCall = SDEHandler.call(table="mapRegions", extension=".jsonl", retries=1)

    if regionsCall["Success"]:

        for eachRegion in regionsCall["Data"]:

            regions[eachRegion["regionID"]] = eachRegion
            regions[eachRegion["regionID"]]["name"] = eachRegion["name"][language]
            
            if "description" in eachRegion:
                regions[eachRegion["regionID"]]["description"] = eachRegion["description"][language]

    else:
         
        raise Exception("Failed to get list of regions.")

    # Memory cleanup
    del regionsCall

    print("[{Time}] Getting Constellations...\n".format(Time=getTimeMark()))

    constellationsCall = SDEHandler.call(table="mapConstellations", extension=".jsonl", retries=1)

    if constellationsCall["Success"]:

        for eachConstellation in constellationsCall["Data"]:

            constellations[eachConstellation["constellationID"]] = eachConstellation
            constellations[eachConstellation["constellationID"]]["name"] = eachConstellation["name"][language]

    else:
         
        raise Exception("Failed to get list of constellations.")

    # Memory cleanup
    del constellationsCall

    print("[{Time}] Getting Stargates...\n".format(Time=getTimeMark()))

    stargatesCall = SDEHandler.call(table="mapStargates", extension=".jsonl", retries=1)

    if stargatesCall["Success"]:

        for eachStargate in stargatesCall["Data"]:

            stargates[eachStargate["stargateID"]] = eachStargate

    else:
         
        raise Exception("Failed to get list of stargates.")

    # Memory cleanup
    del stargatesCall

    print("[{Time}] Getting Station Operations...\n".format(Time=getTimeMark()))

    stationOperationsCall = SDEHandler.call(table="stationOperations", extension=".jsonl", retries=1)

    if stationOperationsCall["Success"]:

        for eachStationOperation in stationOperationsCall["Data"]:

            stationOperations[eachStationOperation["operationID"]] = eachStationOperation
            stationOperations[eachStationOperation["operationID"]]["operationName"] = eachStationOperation["operationName"][language]

            if "description" in eachStationOperation:
                stationOperations[eachStationOperation["operationID"]]["description"] = eachStationOperation["description"][language]

    else:
         
        raise Exception("Failed to get list of station operations.")

    # Memory cleanup
    del stationOperationsCall

    print("[{Time}] Getting NPC Corporations...\n".format(Time=getTimeMark()))

    npcCorporationsCall = SDEHandler.call(table="npcCorporations", extension=".jsonl", retries=1)

    if npcCorporationsCall["Success"]:

        for eachNpcCorporation in npcCorporationsCall["Data"]:

            npcCorporations[eachNpcCorporation["corporationID"]] = eachNpcCorporation
            npcCorporations[eachNpcCorporation["corporationID"]]["name"] = eachNpcCorporation["name"][language]

            if "description" in npcCorporations[eachNpcCorporation["corporationID"]]:
                npcCorporations[eachNpcCorporation["corporationID"]]["description"] = eachNpcCorporation["description"][language]

    else:
         
        raise Exception("Failed to get list of NPC corporations.")

    # Memory cleanup
    del npcCorporationsCall

    print("[{Time}] Getting Planets...\n".format(Time=getTimeMark()))

    planetsCall = SDEHandler.call(table="mapPlanets", extension=".jsonl", retries=1)

    if planetsCall["Success"]:

        for eachPlanet in planetsCall["Data"]:

            planets[eachPlanet["planetID"]] = eachPlanet
            if "uniqueName" in eachPlanet:
                planets[eachPlanet["planetID"]]["uniqueName"] = eachPlanet["uniqueName"][language]

    else:
         
        raise Exception("Failed to get list of planets.")

    # Memory cleanup
    del planetsCall

    print("[{Time}] Getting Moons...\n".format(Time=getTimeMark()))

    moonsCall = SDEHandler.call(table="mapMoons", extension=".jsonl", retries=1)

    if moonsCall["Success"]:

        for eachMoon in moonsCall["Data"]:

            moons[eachMoon["moonID"]] = eachMoon
            if "uniqueName" in eachMoon:
                moons[eachMoon["moonID"]]["uniqueName"] = eachMoon["uniqueName"][language]

    else:
         
        raise Exception("Failed to get list of moons.")

    # Memory cleanup
    del moonsCall

    print("[{Time}] Getting Stations...\n".format(Time=getTimeMark()))

    stationsCall = SDEHandler.call(table="npcStations", extension=".jsonl", retries=1)

    if stationsCall["Success"]:

        for eachStation in stationsCall["Data"]:

            stations[eachStation["stationID"]] = eachStation

            # Some planets and moons have unique names, so we need to check for those first before falling back to the default location naming scheme
            if eachStation["orbitID"] in moons and "uniqueName" in moons[eachStation["orbitID"]]:
                location = moons[eachStation["orbitID"]]["uniqueName"]
            elif eachStation["orbitID"] in planets and "uniqueName" in planets[eachStation["orbitID"]]:
                location = "{planet}{moon}".format(
                    planet = planets[eachStation["orbitID"]]["uniqueName"],
                    moon = (" - Moon " + str(eachStation["orbitIndex"])) if "orbitIndex" in eachStation else ""
                )
            else:
                location = "{system}{planet}{moon}".format(
                    system = systems[eachStation["solarSystemID"]]["name"],
                    planet = (" " + romanNumerals[eachStation["celestialIndex"] - 1]) if "celestialIndex" in eachStation else "",
                    moon = (" - Moon " + str(eachStation["orbitIndex"])) if "orbitIndex" in eachStation else ""
                )

            stations[eachStation["stationID"]]["name"] = "{location} - {corporation}{operation}".format(
                location = location,
                corporation = npcCorporations[eachStation["ownerID"]]["name"],
                operation = (" " + stationOperations[eachStation["operationID"]]["operationName"] if eachStation["useOperationName"] else "")
            )

    else:
         
        raise Exception("Failed to get list of stations.")

    # Memory cleanup
    del stationsCall

    print("[{Time}] Aggregating Data...\n".format(Time=getTimeMark()))

    for eachSystemID, eachSystem in systems.items():

        systems[eachSystemID]["constellationName"] = constellations[eachSystem["constellationID"]]["name"]
        systems[eachSystemID]["regionName"] = regions[eachSystem["regionID"]]["name"]

        if "stargateIDs" in systems[eachSystemID]:

            systems[eachSystemID]["connectedSystemIDs"] = []
            systems[eachSystemID]["connectedSystemNames"] = []

            for eachStargate in systems[eachSystemID]["stargateIDs"]:

                systems[eachSystemID]["connectedSystemIDs"].append(stargates[eachStargate]["destination"]["solarSystemID"])
                systems[eachSystemID]["connectedSystemNames"].append(systems[stargates[eachStargate]["destination"]["solarSystemID"]]["name"])

    print("[{Time}] - Exporting Data...\n".format(Time=getTimeMark()))

    with open("Static/geographicInformationV7.json", "w") as outputFile:
        json.dump(systems, outputFile, indent=1)

    with open("Static/stationInformationV1.json", "w") as outputFile:
        json.dump(stations, outputFile, indent=1)

except:

    traceback.print_exc()

    error = traceback.format_exc()

    makeLogEntry(sq1Database, "Unknown Geography Mapper Error", error)

sq1Database.close()

print("\n[{Time}] Concluded!".format(Time=getTimeMark()))