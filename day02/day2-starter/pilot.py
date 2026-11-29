# pilot.py - written the night before the Rossmann demo. "It works on my laptop."
import csv

data = []
f = open("data/sample_train.csv")
for r in csv.DictReader(f):
    try:
        data.append([int(r["Store"]), r["Date"], int(r["Sales"]),
                     int(r["Customers"]), r["Open"] == "1", r["Promo"] == "1"])
    except:
        pass

t = {}
for d in data:
    if d[4]:
        if d[0] not in t:
            t[d[0]] = [0, 0]
        t[d[0]][0] += d[2]
        t[d[0]][1] += d[3]

for s in t:
    print(s, t[s][0] / t[s][1])
