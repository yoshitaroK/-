#!/bin/bash
cd /tmp/claude-0/s/813403048463/scratchpad/w/bl; HB=/tmp/claude-0/s/813403048463/scratchpad/w TH=1 nice -n 0 /tmp/claude-0/s/813403048463/scratchpad/bl/bin/python dyn.py $1 1600 2 /tmp/claude-0/s/813403048463/scratchpad/w/dy $2 >> /tmp/claude-0/s/813403048463/scratchpad/log/dy_$1_${2/\//-}.log 2>&1
