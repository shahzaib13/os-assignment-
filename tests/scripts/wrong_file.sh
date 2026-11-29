#!/bin/bash
cd ..
cd ..
make run-server args="-p 8001" &
sleep 3

echo "[file does not exist]"
make run-client args="-p 8001 -f /nofile.txt"
echo

pkill -f ./server
