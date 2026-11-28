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

python3 captura_server.py &

docker run -it --rm --net=host --ipc=host \
  --user $(id -u):$(id -g) \
  -v "/home/jet/Desktop/disciplinas/sbd2/bot:/app" -w /app \
  -v /tmp:/tmp \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -e WAYLAND_DISPLAY=$WAYLAND_DISPLAY \
  -e XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR \
  -v $XDG_RUNTIME_DIR:$XDG_RUNTIME_DIR \
  -v /run/dbus:/run/dbus \
  -v /var/run/dbus:/var/run/dbus \
  -v /etc/machine-id:/etc/machine-id:ro \
  -e DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS \
  -e HOME=/app \
  --env-file /home/jet/Desktop/disciplinas/sbd2/bot/.env \
  assistente-bot \
  python3 script.py --provider gemini
  #python3 script.py --provider gemini --kb ""
  #python3 script.py --provider gemini --vision
  #python3 script.py --provider gemini --vision --kb ""

# --vision: disable EasyOCR, send images directly to Gemini
# --kb: KnowledgeBase file path
