from tkinter import font
from PIL import Image, ImageTk #NO IDEA WHY, THIS LOADS PIL IMAGE IN FILES_TO_IMAGES

class GuiColors(object):
    ######################################################
    # commonly used GUI colors
    ######################################################
    AMBER = '#ffbf00'
    WHITE = '#fbfbf8' #off white
    BLACK = '#1b1e23'

    GREY = '#a9a9b0'
    DARK_GREY = '#4d4e4f'
    GREY_BLUE = '#a5cade'

    LIGHT_BLUE = '#0099cc'
    BLUE = '#1261a0'
    DARK_BLUE = '#0000cd'
    
    LIGHT_RED = '#c74a42'
    RED = '#d92121'
    DARK_RED = '#ae1b06'
    
    GREEN = '#bce5c6'

class GuiFonts(object):
    ######################################################
    # commonly used font.Fonts
    # requires that tk.Tk() root is in scope
    ######################################################

    def __init__(self, root):
        self._root = root #fonts cannot be created without tkinter root

        self.FONT14 = font.Font(family='Helvetica',size=14)
        self.FONT13 = font.Font(family='Helvetica',size=13)
        self.FONT12B = font.Font(family='Helvetica',size=12,weight='bold')
        self.FONT12 = font.Font(family='Helvetica',size=12)
        self.FONT11B = font.Font(family='Helvetica',size=11, weight='bold')
        self.FONT10B = font.Font(family='Helvetica',size=10,weight='bold')
        self.FONT10 = font.Font(family='Helvetica',size=10)
        self.FONT8 = font.Font(family='Helvetica',size=8)