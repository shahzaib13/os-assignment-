#!/bin/bash
cd ..
cd ..
make run-server args="-p 8001" &
sleep 3

echo "[ip abc]"
make run-client args="-i abc -p 8001"
echo

pkill -f ./server
