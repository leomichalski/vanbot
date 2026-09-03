#!/bin/bash

source /home/jet/python_envs/pollute-env/bin/activate
source .env

xhost +local:
gsettings set org.gnome.desktop.interface enable-animations false

python3 script.py
