#!/bin/bash

docker run --rm \
  -v "/home/jet/Desktop/disciplinas/sbd2/bot:/app" \
  -w /app \
  -v /tmp:/tmp \
  assistente-bot \
  python3 script.py --trigger-clipboard
