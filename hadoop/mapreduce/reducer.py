#!/usr/bin/env python3
import sys

salesTotal = 0
oldKey = None

for line in sys.stdin:
    data_mapped = line.strip().split("\t")

    if len(data_mapped) != 2:
        continue

    thisKey, thisSale = data_mapped

    if oldKey is not None and oldKey != thisKey:
        print("{}\t{:.2f}".format(oldKey, salesTotal))
        salesTotal = 0

    oldKey = thisKey
    salesTotal += float(thisSale)

if oldKey is not None:
    print("{}\t{:.2f}".format(oldKey, salesTotal))
