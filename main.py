#!/usr/bin/python
# -*- coding:utf-8 -*-
import sys
import os
import RPi.GPIO as GPIO
from waveshare_epd import epd2in7
import time
from PIL import Image,ImageDraw,ImageFont
import traceback

def buildScreen(screen):
    if screen:
            #init building to screen
        epd = epd2in7.EPD()
        epd.init()
        image = Image.new('1', (epd2in7.EPD_WIDTH, epd2in7.EPD_HEIGHT), 255)    # 255: clear the image with white
        draw = ImageDraw.Draw(image)
        font = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf', 18)

        
        
        # Title
        draw.text((2, 0), f'Ciwa - /2277', font = font, fill = 0) #Title Text
        
        #data (Section 1)
        draw.text((15, 25), "24 Hour Gains", font = font, fill = 0)
        draw.line((0, 40, 180, 40), fill = 0)#horizontal bar under title text
        
        draw.text((50, 75), f"", font = font, fill = 0)
        draw.text((20, 100), "XP Acquired ", font = font, fill = 0)
        
        draw.text((85, 150), f"", font = font, fill = 0)
        draw.text((10, 175), "Levels Gained", font = font, fill = 0)
        
        
        epd.display(epd.getbuffer(image))

buildScreen('1')
