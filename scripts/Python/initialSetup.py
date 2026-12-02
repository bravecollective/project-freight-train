import json
import time
import traceback

from datetime import datetime, timezone
from pathlib import Path

import mysql.connector as DatabaseConnector

from OverhaulConfig import Config

configVariables = Config()

def getTimeMark():

        currentTime = datetime.now(timezone.utc)
        return currentTime.strftime("%d %B, %Y - %H:%M:%S EVE")

def makeLogEntry(passedDatabase, logType, logStatement):

    loggingCursor = passedDatabase.cursor(buffered=True)

    logInsert = "INSERT INTO logs (timestamp, type, actor, details) VALUES (%s, %s, %s, %s)"
    loggingCursor.execute(logInsert, (int(time.time()), logType, "[Initial Setup]", logStatement))
    passedDatabase.commit()

    loggingCursor.close()

def determineClass(data):
    if "regionID" in data and data["regionID"] == 10000070:
        return "Pochven"
    elif "stargateIDs" not in data or len(data["stargateIDs"]) == 0:
        return "Wormhole"
    elif data["securityStatus"] < 0:
        return "Nullsec"
    elif data["securityStatus"] < 0.5:
        return "Lowsec"
    else:
        return "Highsec"

def determineToAdd(data):
    return (
        "securityStatus" in data
        and "position" in data
        and (
            ("stargateIDs" in data and len(data["stargateIDs"]) != 0) #K-Space
            or data["name"].startswith("J") #J-Space
            or data["solarSystemID"] == 31000005 #Thera
        )
        and "regionID" in data
        and data["regionID"] not in [10000019, 10000017, 10000004] #Jove Regions
    )

print("[{Time}] Starting Update...\n".format(Time=getTimeMark()))

sq1Database = DatabaseConnector.connect(
    user=configVariables.database.username,
    password=configVariables.database.password,
    host=configVariables.database.server,
    port=int(configVariables.database.port),
    database=configVariables.database.name
)


try:

    with open(Path(__file__).parent / "Static" / "geographicInformationV7.json") as systemsFile:
        systemsData = json.load(systemsFile)

    with open(Path(__file__).parent / "Static" / "stationInformationV1.json") as stationsFile:
        stationsData = json.load(stationsFile)

    systemsTuple = [
        (id, data["name"], data["regionID"], data["regionName"], determineClass(data), data["securityStatus"], data["position"]["x"], data["position"]["y"], data["position"]["z"]) 
        for id, data in systemsData.items() 
        if determineToAdd(data)
    ]
    stationsTuple = [
        (id, data["name"], data["solarSystemID"])
        for id, data in stationsData.items()
    ]

    deletionCursor = sq1Database.cursor(buffered=True)
    checkCursor = sq1Database.cursor(buffered=True)
    updateCursor = sq1Database.cursor(buffered=True)

    print("[{Time}] Deleting Systems...".format(Time=getTimeMark()))
    deletionCursor.execute("DELETE FROM evesystems")
    print("[{Time}] Deleting Stations...".format(Time=getTimeMark()))
    deletionCursor.execute("DELETE FROM evestations")

    print("[{Time}] Inserting Systems...".format(Time=getTimeMark()))
    systemsUpdate = "INSERT INTO evesystems (id, name, regionid, regionname, class, security, x, y, z) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
    updateCursor.executemany(systemsUpdate, systemsTuple)

    print("[{Time}] Inserting Stations...".format(Time=getTimeMark()))
    stationsUpdate = "INSERT INTO evestations (id, name, systemid) VALUES (%s, %s, %s)"
    updateCursor.executemany(stationsUpdate, stationsTuple)

    optionsCheck = "SELECT iteration FROM options"
    checkCursor.execute(optionsCheck)

    if checkCursor.rowcount == 0:

        print("[{Time}] Inserting Default Options...".format(Time=getTimeMark()))
        optionsUpdate = """INSERT INTO options (
            contractcorporation, 
            onlyapprovedroutes, 
            allowhighsectohighsec, 
            allowlowsec, 
            allownullsec, 
            allowwormholes, 
            allowpochven, 
            allowrush, 
            contractexpiration,
            contracttimetocomplete,
            rushcontractexpiration,
            rushcontracttimetocomplete,
            rushmultiplier, 
            nonstandardmultiplier, 
            maxvolume, 
            maxcollateral, 
            blockaderunnercutoff, 
            maxthresholdprice, 
            highsectohighsecmaxvolume, 
            gateprice, 
            maxwormholevolume, 
            wormholeprice, 
            maxpochvenvolume, 
            pochvenprice, 
            minimumprice,
            maximumprice,
            minimumrushpremium,
            collateralpremium,
            highcollateralcutoff,
            highcollateralpenalty,
            highcollateralblockaderunnerpenalty
        ) VALUES (
            'CCP Alliance', 0, 0, 1, 1, 1, 1, 1, 7, 3, 3, 1, 1.5, 2, 320000, 10000000000, 13000, 1000, 1000000, 10, 40000, 1500, 40000, 2000, 1000000, 1000000000, 5000000, 0.25, 3000000000, 50000000, 10000000)"""
        updateCursor.execute(optionsUpdate)
    else:
        print("[{Time}] Default Options were not added due to Options already being present.".format(Time=getTimeMark()))

    print("[{Time}] Committing Transaction...\n".format(Time=getTimeMark()))
    sq1Database.commit()

    deletionCursor.close()
    checkCursor.close()
    updateCursor.close()

except:

    traceback.print_exc()

    error = traceback.format_exc()

    makeLogEntry(sq1Database, "Unknown Initial Setup Error", error)

sq1Database.close()

print("\n[{Time}] Concluded!".format(Time=getTimeMark()))