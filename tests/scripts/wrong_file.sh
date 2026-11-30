#!/bin/bash
cd ../..
make run-server args="-p 8001" &
sleep 3
make run-client args="-p 8001 -f /nofile.txt"
pkill -f ./server
