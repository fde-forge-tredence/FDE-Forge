# pilot_explained.py - the SAME code as pilot.py, with comments.
# Read this to understand what pilot.py does. Don't edit pilot.py.
#
# The job: for each store, work out the "average ticket"
#   = total sales / total customers  (how much one customer spends)
# Only open days with customers should count.

import csv                                  # Python's CSV reader. Like a C library you #include.

# ---- Part 1: read the file into a list --------------------------------
data = []                                   # an empty list. Like a growable array in C.
f = open("data/sample_train.csv")           # like fopen(). PROBLEM: never closed (no fclose).
for r in csv.DictReader(f):                 # loop over rows. r is one row, read by column name:
                                            #   r["Sales"] -> "6000" (always text)
    try:
        data.append([                       # add one row to the list, as 6 values:
            int(r["Store"]),                #   [0] store number   text -> int, like atoi()
            r["Date"],                      #   [1] date, kept as text
            int(r["Sales"]),                #   [2] sales          crashes on "abc"
            int(r["Customers"]),            #   [3] customers      crashes on "" (blank)
            r["Open"] == "1",               #   [4] open?   True only if "1". "yes" -> False!
            r["Promo"] == "1",              #   [5] promo?
        ])
    except:                                 # PROBLEM: catch EVERY error...
        pass                                # ...and do nothing. The bad row just vanishes.
                                            # No message, no count. Nobody ever knows.

# ---- Part 2: add up sales and customers per store ---------------------
t = {}                                      # a dict: store number -> [total sales, total customers]
for d in data:                              # d is one row: d[0] store, d[2] sales, d[3] customers
    if d[4]:                                # only open days (d[4] = open?)
                                            # PROBLEM: no check for customers > 0.
                                            # Store 3 has an open day with 3000 sales and 0 customers.
        if d[0] not in t:                   # first time we see this store?
            t[d[0]] = [0, 0]                #   start its totals at 0
        t[d[0]][0] += d[2]                  # add sales
        t[d[0]][1] += d[3]                  # add customers

# ---- Part 3: print the answer -----------------------------------------
for s in t:                                 # for each store number
    print(s, t[s][0] / t[s][1])             # total sales / total customers
                                            # Store 3: (3000 + 2000) / (0 + 250) = 20.0
                                            # Right answer: only the day with customers: 2000 / 250 = 8.0
                                            # PROBLEM: print, not a log. Not rounded. Nothing returned,
                                            # so no test can check it.
