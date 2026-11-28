#!/bin/bash

source /home/jet/Desktop/disciplinas/sbd2/bot/.env

xhost +local:
gsettings set org.gnome.desktop.interface enable-animations false

echo "
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀| Ctrl  |
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀|  Alt  |
⠀⠀⠀⠀⠀⠀⠀⣿⠀⠀⡄⠀⠀⣤⠇⠀⠀|__ A __|
⠀⠀⠀⢱⠀⠀⡜⣹⢠⠀⣇⡠⠚⠟⢀⣀⢤⠄\/
⠀⠀⠀⢸⢀⡼⠀⠐⠁⠀⠉⠀⠚⠊⠉⣁⠊⠀⣀⡀
⠒⢦⠤⠼⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⣊⣀
⠀⠀⢳⣤⣴⣶⣿⣿⣿⣿⣿⣿⣿⣶⣶⣤⣤⣿⡏⠁
⠀⠀⠈⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡋⠁⠀
⠀⠀⠀⣿⡿⠿⠿⠛⠛⠛⠋⠉⠉⠙⠛⢫⡍⡹⠀⠀
⠀⢠⡎⠀⠀⠀⠠⢒⠖⠀⠀⠀⠀⣀⣤⣶⣿⠂⠀⠀
⠀⠀⠸⣷⣶⣶⣶⣶⣶⣶⣾⣿⣿⠿⠿⠟⠛⠀⠀⠀
⠀⠀⠀⠘⣿⣿⣿⠛⠛⠉⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀
"

docker run -it --rm --net=host --ipc=host \
  --user $(id -u):$(id -g) \
  -v "/home/jet/Desktop/disciplinas/sbd2/bot:/app" -w /app \
  -v /tmp:/tmp \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -e DBUS_SESSION_BUS_ADDRESS="$DBUS_SESSION_BUS_ADDRESS" \
  -e WAYLAND_DISPLAY="$WAYLAND_DISPLAY" \
  -e XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" \
  -v "$XDG_RUNTIME_DIR:$XDG_RUNTIME_DIR" \
  -v $XDG_RUNTIME_DIR:$XDG_RUNTIME_DIR \
  -v /run/dbus:/run/dbus \
  -v /var/run/dbus:/var/run/dbus \
  -v /etc/machine-id:/etc/machine-id:ro \
  -e HOME=/app \
  --env-file /home/jet/Desktop/disciplinas/sbd2/bot/.env \
  assistente-bot \
  python3 script.py --provider gemini

