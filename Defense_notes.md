# should check argv and take only a json file (file that has .json extention)

# pacgums = {"y":[True, False, False, True]} => acces to the cells pacgums or remove a pacgum O(1)

# my suggestion for cheat mode is make the player not touchable by ghosts

# you should take this to consideration:

pygame	                MiniLibX equivalent

pygame.image.load()	    mlx_xpm_file_to_image() (XPM only, no PNG/JPG in standard MiniLibX, Codom mlx )
surface.blit()	        mlx_put_image_to_window() for image to window. For image to image, write your own pixel-copy function.

win/lose images dimentions :
Fin tktab: 186, 768
SAVE button: 446, 1004		WIDTH, HIGHT: 314, 114
