import pygame
import sys  
import math

pygame.init() # initialize pygame modules 
width, height = 800, 600 
screen = pygame.display.set_mode((width, height)) # create a window
pygame.display.set_caption("Julia Set Plotter") # set the window title

max_iter = 256

a = float(input("Real Part: "))
b = float(input("Imaginary Part: "))

c = complex(a, b) # create a complex number 

def julia(z, c, max_iter):
    for i in range(max_iter):
        z = z**2 + c
        if abs(z) > 2:
            smooth = i - math.log2(math.log2(abs(z)))
            return smooth
    return max_iter 

for x in range(width):
    for y in range(height): 
        real = x / width * 4 - 2
        imag = y / height * 3 - 1.5
        z = complex(real, imag) 
        iter_count = julia(z,c,max_iter)
        iter_count = max(0, min(iter_count, max_iter))
        brightness = int(iter_count / max_iter * 255) #grey
        t = iter_count / max_iter  # t is between 0 and 1
        r = int(9 * (1-t) * t**3 * 255)
        g = int(15 * (1-t)**2 * t**2 * 255)
        b = int(8.5 * (1-t)**3 * t * 255)
        color = (r, g, b)
        if iter_count == max_iter: 
            color = (0,0,0)
        screen.set_at((x,y), color)
pygame.display.update()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()