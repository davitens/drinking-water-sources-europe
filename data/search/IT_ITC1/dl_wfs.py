import json, subprocess, urllib.parse, time
base = "https://gisserver.territorio.csi.it/geoserver/decsiraogc_operecaptazione/ows"
for lay in ["Pozzo", "Sorgente", "Presa", "TrinceaDrenante", "Fontanile"]:
    out = []
    start = 0
    step = 1500
    while True:
        q = {"service": "WFS", "version": "1.1.0", "request": "GetFeature",
             "typeName": f"decsiraogc_operecaptazione:{lay}",
             "outputFormat": "application/json", "maxFeatures": str(step),
             "startIndex": str(start)}
        d = None
        for attempt in range(6):
            r = subprocess.run(["curl", "-s", "-m", "150", base + "?" + urllib.parse.urlencode(q)],
                               capture_output=True)
            try:
                d = json.loads(r.stdout)
                break
            except Exception:
                time.sleep(5)
        if d is None:
            print(lay, "FAIL at", start, flush=True)
            break
        fs = d.get("features", [])
        out += fs
        print(lay, start, len(fs), flush=True)
        if len(fs) < step:
            break
        start += step
    json.dump(out, open(f"/tmp/opencode/piemonte/{lay}.json", "w"))
    print(lay, "TOTAL", len(out), flush=True)
print("DONE", flush=True)
