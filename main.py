##############################################
 #  @filename   :   main.py                 #
 #  @brief      :   2.7inch e-paper display #
 #  @author     :   Kevin Stillman          #
##############################################



import epd2in7
import lgpio as GPIO
import asyncio
from PIL import Image 
from PIL import ImageFont
from PIL import ImageDraw
from datetime import datetime

 


    
def button_press(channel):
    if channel == button1_pin:
        print(f'Button 1 pressed! Refreshing..')
        buildScreen("osrs")

    if channel == button2_pin:
        print('no use yet!')
    
    if channel == button3_pin:
        print('Button 3 pressed! Clearing screen..')
        buildScreen("clear")
        print('Button 3 pressed, clearing screen.')
    
    if channel == button4_pin:
        print('Button 4 pressed! This is the quit button, goodbye!')
        quit()
        
def buildScreen(screen):

	epd = epd2in7.EPD()
	epd.init()
	image = Image.new('1', (epd2in7.EPD_WIDTH, epd2in7.EPD_HEIGHT), 255)    # 255: clear the image with white
	draw = ImageDraw.Draw(image)
	font = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf', 18)
	global totalLvl
	global xpGained
	global lvlGained
	
	
	# Title
	draw.text((2, 0), f'Ciwa - {totalLvl}/2277', font = font, fill = 0) #Title Text
	
	#data (Section 1)
	draw.text((15, 25), "24 Hour Gains", font = font, fill = 0)
	draw.line((0, 40, 180, 40), fill = 0)#horizontal bar under title text
	
	draw.text((50, 75), f"{str(xpGained)}", font = font, fill = 0)
	draw.text((20, 100), "XP Acquired ", font = font, fill = 0)
	
	draw.text((85, 150), f"{lvlGained}", font = font, fill = 0)
	draw.text((10, 175), "Levels Gained", font = font, fill = 0)       
  
        

	epd.display_frame(epd.get_frame_buffer(image))
	print('Draw Executed via BuildScreen command')                

# BUTTONS
GPIO.setmode(GPIO.BCM)

button1_pin = 5
button2_pin = 6
button3_pin = 13
button4_pin = 19

# set the input pins as pull-downs to avoiud false inputs

GPIO.setup(button1_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button2_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button3_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button4_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)

GPIO.add_event_detect(button1_pin, GPIO.FALLING, callback = button_press, bouncetime = 200)
GPIO.add_event_detect(button2_pin, GPIO.FALLING, callback = button_press, bouncetime = 200)
GPIO.add_event_detect(button3_pin, GPIO.FALLING, callback = button_press, bouncetime = 200)
GPIO.add_event_detect(button4_pin, GPIO.FALLING, callback = button_press, bouncetime = 200)





buildScreen(1)


run = True

while run:
    break
    
    
    
if __name__ == "__main__":
    asyncio.run(main())
