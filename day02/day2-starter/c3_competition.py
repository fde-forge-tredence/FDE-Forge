# c3_competition.py  (legacy: crashes on blanks, goes negative, accepts nonsense)
def comp_months(d, m, y):
    return (d.year - int(y)) * 12 + d.month - int(m)
