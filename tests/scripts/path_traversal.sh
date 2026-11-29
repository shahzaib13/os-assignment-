#!/bin/bash
cd ..
cd ..
make run-server args="-p 8001" &
sleep 3

echo "[Path teversal attempt]"
make run-client args="-p 8001 -f /../Makefile"
echo

pkill -f ./server
