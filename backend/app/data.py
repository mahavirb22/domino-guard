from copy import deepcopy

CATEGORIES = {
    "power": ("Power", 8),
    "water": ("Water supply", 9),
    "telecom": ("Communications", 8),
    "health": ("Emergency healthcare", 10),
    "transport": ("Transportation", 6),
    "shelter": ("Emergency shelters", 8),
    "response": ("Emergency response", 10),
}

ASSETS = [
    {"id":"P01","name":"North Grid Substation","category":"power","zone":"North","lat":28.6501,"lng":77.2301,"importance":10,"population":180000,"condition":"Undamaged","operational":"Operational","repair_cost":90000,"repair_duration":8,"workforce":3,"backup":True,"backup_hours":12,"capacity":1.0,"max_capacity":1.0},
    {"id":"P02","name":"Central Grid Substation","category":"power","zone":"Central","lat":28.6151,"lng":77.2101,"importance":10,"population":220000,"condition":"Undamaged","operational":"Operational","repair_cost":95000,"repair_duration":9,"workforce":3,"backup":True,"backup_hours":8,"capacity":1.0,"max_capacity":1.0},
    {"id":"P03","name":"East Distribution Hub","category":"power","zone":"East","lat":28.6301,"lng":77.2701,"importance":9,"population":140000,"condition":"Undamaged","operational":"Operational","repair_cost":55000,"repair_duration":6,"workforce":2,"backup":True,"backup_hours":6,"capacity":1.0,"max_capacity":1.0},
    {"id":"P04","name":"South Distribution Hub","category":"power","zone":"South","lat":28.5901,"lng":77.2201,"importance":9,"population":130000,"condition":"Undamaged","operational":"Operational","repair_cost":52000,"repair_duration":6,"workforce":2,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"P05","name":"West Transformer Array","category":"power","zone":"West","lat":28.6201,"lng":77.1701,"importance":8,"population":110000,"condition":"Undamaged","operational":"Operational","repair_cost":48000,"repair_duration":5,"workforce":2,"backup":True,"backup_hours":4,"capacity":1.0,"max_capacity":1.0},
    {"id":"W01","name":"River Water Treatment Plant","category":"water","zone":"North","lat":28.6551,"lng":77.2251,"importance":10,"population":190000,"condition":"Undamaged","operational":"Operational","repair_cost":85000,"repair_duration":7,"workforce":3,"backup":True,"backup_hours":10,"capacity":1.0,"max_capacity":1.0},
    {"id":"W02","name":"Central Pumping Station","category":"water","zone":"Central","lat":28.6121,"lng":77.2051,"importance":9,"population":200000,"condition":"Undamaged","operational":"Operational","repair_cost":60000,"repair_duration":6,"workforce":2,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"W03","name":"South Reservoir","category":"water","zone":"South","lat":28.5851,"lng":77.2151,"importance":8,"population":120000,"condition":"Undamaged","operational":"Operational","repair_cost":45000,"repair_duration":5,"workforce":2,"backup":True,"backup_hours":18,"capacity":1.0,"max_capacity":1.0},
    {"id":"W04","name":"East Elevated Tank","category":"water","zone":"East","lat":28.6351,"lng":77.2751,"importance":8,"population":90000,"condition":"Undamaged","operational":"Operational","repair_cost":42000,"repair_duration":4,"workforce":2,"backup":True,"backup_hours":14,"capacity":1.0,"max_capacity":1.0},
    {"id":"T01","name":"North Telecom Tower","category":"telecom","zone":"North","lat":28.6481,"lng":77.2351,"importance":8,"population":150000,"condition":"Undamaged","operational":"Operational","repair_cost":38000,"repair_duration":4,"workforce":2,"backup":True,"backup_hours":8,"capacity":1.0,"max_capacity":1.0},
    {"id":"T02","name":"Central Communications Hub","category":"telecom","zone":"Central","lat":28.6171,"lng":77.2121,"importance":10,"population":240000,"condition":"Undamaged","operational":"Operational","repair_cost":70000,"repair_duration":7,"workforce":3,"backup":True,"backup_hours":6,"capacity":1.0,"max_capacity":1.0},
    {"id":"T03","name":"East Telecom Relay","category":"telecom","zone":"East","lat":28.6321,"lng":77.2681,"importance":7,"population":100000,"condition":"Undamaged","operational":"Operational","repair_cost":30000,"repair_duration":3,"workforce":1,"backup":True,"backup_hours":5,"capacity":1.0,"max_capacity":1.0},
    {"id":"H01","name":"Central Medical Hospital","category":"health","zone":"Central","lat":28.6101,"lng":77.2081,"importance":10,"population":85000,"condition":"Undamaged","operational":"Operational","repair_cost":120000,"repair_duration":10,"workforce":4,"backup":True,"backup_hours":9,"capacity":1.0,"max_capacity":1.0},
    {"id":"H02","name":"North Primary Health Centre","category":"health","zone":"North","lat":28.6451,"lng":77.2281,"importance":9,"population":65000,"condition":"Undamaged","operational":"Operational","repair_cost":65000,"repair_duration":6,"workforce":2,"backup":True,"backup_hours":7,"capacity":1.0,"max_capacity":1.0},
    {"id":"H03","name":"South Primary Health Centre","category":"health","zone":"South","lat":28.5881,"lng":77.2181,"importance":9,"population":55000,"condition":"Undamaged","operational":"Operational","repair_cost":60000,"repair_duration":6,"workforce":2,"backup":True,"backup_hours":5,"capacity":1.0,"max_capacity":1.0},
    {"id":"R01","name":"Central Fire and Rescue","category":"response","zone":"Central","lat":28.6081,"lng":77.2141,"importance":10,"population":180000,"condition":"Undamaged","operational":"Operational","repair_cost":80000,"repair_duration":7,"workforce":3,"backup":True,"backup_hours":10,"capacity":1.0,"max_capacity":1.0},
    {"id":"R02","name":"North Emergency Centre","category":"response","zone":"North","lat":28.6421,"lng":77.2331,"importance":9,"population":140000,"condition":"Undamaged","operational":"Operational","repair_cost":70000,"repair_duration":6,"workforce":3,"backup":True,"backup_hours":8,"capacity":1.0,"max_capacity":1.0},
    {"id":"R03","name":"Emergency Operations Centre","category":"response","zone":"Central","lat":28.6181,"lng":77.2161,"importance":10,"population":250000,"condition":"Undamaged","operational":"Operational","repair_cost":100000,"repair_duration":8,"workforce":4,"backup":True,"backup_hours":12,"capacity":1.0,"max_capacity":1.0},
    {"id":"S01","name":"North Civic Shelter","category":"shelter","zone":"North","lat":28.6401,"lng":77.2221,"importance":8,"population":4500,"condition":"Undamaged","operational":"Operational","repair_cost":35000,"repair_duration":3,"workforce":1,"backup":True,"backup_hours":20,"capacity":1.0,"max_capacity":1.0},
    {"id":"S02","name":"East Emergency Shelter","category":"shelter","zone":"East","lat":28.6281,"lng":77.2601,"importance":8,"population":3800,"condition":"Undamaged","operational":"Operational","repair_cost":33000,"repair_duration":3,"workforce":1,"backup":True,"backup_hours":16,"capacity":1.0,"max_capacity":1.0},
    {"id":"S03","name":"South Temporary Shelter","category":"shelter","zone":"South","lat":28.5921,"lng":77.2251,"importance":7,"population":3200,"condition":"Undamaged","operational":"Operational","repair_cost":30000,"repair_duration":3,"workforce":1,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"D01","name":"Central Metro Bridge","category":"transport","zone":"Central","lat":28.6141,"lng":77.2181,"importance":8,"population":200000,"condition":"Undamaged","operational":"Operational","repair_cost":75000,"repair_duration":8,"workforce":3,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"D02","name":"North Access Corridor","category":"transport","zone":"North","lat":28.6381,"lng":77.2241,"importance":7,"population":160000,"condition":"Undamaged","operational":"Operational","repair_cost":40000,"repair_duration":4,"workforce":2,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"D03","name":"East Ring Road Link","category":"transport","zone":"East","lat":28.6261,"lng":77.2521,"importance":7,"population":130000,"condition":"Undamaged","operational":"Operational","repair_cost":38000,"repair_duration":4,"workforce":2,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"D04","name":"South Bypass Bridge","category":"transport","zone":"South","lat":28.5801,"lng":77.2231,"importance":8,"population":140000,"condition":"Undamaged","operational":"Operational","repair_cost":68000,"repair_duration":7,"workforce":3,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"D05","name":"West Transit Link","category":"transport","zone":"West","lat":28.6161,"lng":77.1781,"importance":7,"population":120000,"condition":"Undamaged","operational":"Operational","repair_cost":36000,"repair_duration":4,"workforce":2,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"P06","name":"West Civic Substation","category":"power","zone":"West","lat":28.6231,"lng":77.1691,"importance":8,"population":100000,"condition":"Undamaged","operational":"Operational","repair_cost":46000,"repair_duration":5,"workforce":2,"backup":True,"backup_hours":7,"capacity":1.0,"max_capacity":1.0},
    {"id":"W05","name":"West Water Pump","category":"water","zone":"West","lat":28.6191,"lng":77.1731,"importance":8,"population":105000,"condition":"Undamaged","operational":"Operational","repair_cost":47000,"repair_duration":5,"workforce":2,"backup":False,"backup_hours":0,"capacity":1.0,"max_capacity":1.0},
    {"id":"H04","name":"West Community Clinic","category":"health","zone":"West","lat":28.6211,"lng":77.1811,"importance":8,"population":48000,"condition":"Undamaged","operational":"Operational","repair_cost":52000,"repair_duration":5,"workforce":2,"backup":True,"backup_hours":6,"capacity":1.0,"max_capacity":1.0},
    {"id":"R04","name":"East Rescue Station","category":"response","zone":"East","lat":28.6241,"lng":77.2581,"importance":9,"population":130000,"condition":"Undamaged","operational":"Operational","repair_cost":58000,"repair_duration":5,"workforce":2,"backup":True,"backup_hours":9,"capacity":1.0,"max_capacity":1.0},
    {"id":"T04","name":"West Radio Tower","category":"telecom","zone":"West","lat":28.6251,"lng":77.1751,"importance":7,"population":90000,"condition":"Undamaged","operational":"Operational","repair_cost":28000,"repair_duration":3,"workforce":1,"backup":True,"backup_hours":6,"capacity":1.0,"max_capacity":1.0},
    {"id":"S04","name":"West Relief Shelter","category":"shelter","zone":"West","lat":28.6151,"lng":77.1821,"importance":7,"population":2800,"condition":"Undamaged","operational":"Operational","repair_cost":28000,"repair_duration":3,"workforce":1,"backup":True,"backup_hours":12,"capacity":1.0,"max_capacity":1.0},
]

DEPENDENCIES = [
    {"from":"P01","to":"W01","type":"mandatory"},{"from":"P02","to":"W02","type":"mandatory"},
    {"from":"P04","to":"W03","type":"mandatory"},{"from":"P03","to":"W04","type":"mandatory"},
    {"from":"P01","to":"H02","type":"mandatory"},{"from":"W01","to":"H02","type":"mandatory"},{"from":"T01","to":"H02","type":"alternative"},{"from":"D02","to":"H02","type":"mandatory"},
    {"from":"P02","to":"H01","type":"mandatory"},{"from":"W02","to":"H01","type":"mandatory"},{"from":"T02","to":"H01","type":"mandatory"},{"from":"D01","to":"H01","type":"mandatory"},
    {"from":"P04","to":"H03","type":"mandatory"},{"from":"W03","to":"H03","type":"mandatory"},{"from":"T02","to":"H03","type":"alternative"},{"from":"D04","to":"H03","type":"mandatory"},
    {"from":"P06","to":"H04","type":"mandatory"},{"from":"W05","to":"H04","type":"mandatory"},{"from":"T04","to":"H04","type":"alternative"},{"from":"D05","to":"H04","type":"mandatory"},
    {"from":"P02","to":"R01","type":"mandatory"},{"from":"T02","to":"R01","type":"mandatory"},{"from":"D01","to":"R01","type":"mandatory"},
    {"from":"P01","to":"R02","type":"mandatory"},{"from":"T01","to":"R02","type":"mandatory"},{"from":"D02","to":"R02","type":"mandatory"},
    {"from":"P02","to":"R03","type":"mandatory"},{"from":"T02","to":"R03","type":"mandatory"},{"from":"D01","to":"R03","type":"mandatory"},
    {"from":"P03","to":"R04","type":"mandatory"},{"from":"T03","to":"R04","type":"mandatory"},{"from":"D03","to":"R04","type":"mandatory"},
    {"from":"P01","to":"S01","type":"mandatory"},{"from":"W01","to":"S01","type":"mandatory"},{"from":"D02","to":"S01","type":"mandatory"},
    {"from":"P03","to":"S02","type":"mandatory"},{"from":"W04","to":"S02","type":"mandatory"},{"from":"D03","to":"S02","type":"mandatory"},
    {"from":"P04","to":"S03","type":"mandatory"},{"from":"W03","to":"S03","type":"mandatory"},{"from":"D04","to":"S03","type":"mandatory"},
    {"from":"P06","to":"S04","type":"mandatory"},{"from":"W05","to":"S04","type":"mandatory"},{"from":"D05","to":"S04","type":"mandatory"},
    {"from":"P02","to":"T02","type":"mandatory"},{"from":"P01","to":"T01","type":"mandatory"},{"from":"P03","to":"T03","type":"mandatory"},{"from":"P06","to":"T04","type":"mandatory"},
]

SCENARIOS = [
    {"id":"metro-flood","name":"Central Flood Cascades","disaster":"Flood","severity":0.75,"description":"Flooding disrupts the central substation, pumping station and bridge.","damaged":["P02","W02","D01","T02"],"backup_resources":{"P02":4,"W02":6}},
    {"id":"north-earthquake","name":"North Corridor Earthquake","disaster":"Earthquake","severity":0.82,"description":"Structural damage cascades across the northern utility corridor.","damaged":["P01","W01","D02","T01"],"backup_resources":{"P01":3,"W01":8}},
    {"id":"east-cyclone","name":"East Cyclone Impact","disaster":"Cyclone","severity":0.68,"description":"Cyclone damage affects eastern power and telecommunications.","damaged":["P03","T03","D03","W04"],"backup_resources":{"P03":5,"T03":4}},
]

def asset_list(): return deepcopy(ASSETS)
def dependency_list(): return deepcopy(DEPENDENCIES)
def scenario_list(): return deepcopy(SCENARIOS)
