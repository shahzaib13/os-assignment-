#!/bin/bash
cd ../..
make run-server args="-p 8001" &
sleep 3
make run-client args="-i abc -p 8001"
pkill -f ./server
