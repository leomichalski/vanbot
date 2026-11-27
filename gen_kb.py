import os
import easyocr
import numpy as np
import cv2

print("Carregando modelo EasyOCR na memória (aguarde)...")
reader = easyocr.Reader(['pt', 'en'], gpu=True)
print("Modelo EasyOCR carregado com sucesso!")

folder = "/home/jet/Downloads/drive-download-20261110T151739Z-1-001"

files = os.listdir(folder)

for f in files:
  print(os.path.join(folder, f))
  img = os.path.join(folder, f)
  img = cv2.imread(img)
  text = reader.readtext(img, detail=0)
#  text = "\n".join(text)
#  if not text.strip():
#    print("ERROR " * 200)
#    exit
  print(text)
