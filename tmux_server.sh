#!/bin/bash
tmux new-session -d -s "vanbot" "python3 captura_server.py & ./server.sh"
