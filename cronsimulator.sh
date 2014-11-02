#!/bin/bash

while true
do
  python graphite-hw-stats.py -l $1 -o $2 -c $3 -v
  sleep 60
done
