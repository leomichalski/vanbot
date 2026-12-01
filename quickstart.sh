wget -O install_docker.sh https://get.docker.com &
sudo apt install xclip gnome-screenshot tmux; sh install_docker.sh

python3 env_crypto.py decrypt

# docker without sudo
sudo groupadd docker
sudo usermod -aG docker $USER
newgrp docker

# docker run
docker build -t aaaa-aaaaa .
sh tmux_server.sh
