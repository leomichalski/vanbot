import pyautogui

# Captures a 300x400 box starting from the top-left corner (0,0)
region_image = pyautogui.screenshot(region=(0, 0, 300, 400))
region_image.save('region_screenshot0.png')
