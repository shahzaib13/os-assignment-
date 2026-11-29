#!/bin/bash
cd ..
cd .. 
make run-server args="-p 8001" &
sleep 3

echo "[port 9999, no server running]"
make run-client args="-p 9999"
echo


pkill -f ./server
