#!/usr/bin/env python3
import sys

oldKey = None
maxSale = 0

for line in sys.stdin:
    data = line.strip().split("\t")

    if len(data) != 2:
        continue

    thisKey, thisSale = data
    thisSale = float(thisSale)

    if oldKey is not None and oldKey != thisKey:
        print("{}\t{:.2f}".format(oldKey, maxSale))
        maxSale = 0

    oldKey = thisKey

    if thisSale > maxSale:
        maxSale = thisSale

if oldKey is not None:
    print("{}\t{:.2f}".format(oldKey, maxSale))
