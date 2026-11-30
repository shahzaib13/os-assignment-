#!/bin/bash
cd ../..
make run-server args="-p 8001" &
sleep 3
make run-client args="-p 9999"
pkill -f ./server
