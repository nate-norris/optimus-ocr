import tkinter as tk #row col and window setup
from ttkthemes import ThemedTk

from gui_logic import GuiLogic #logic for builders
from image_manipulate.files_to_images import FilesToImages #clear files on exit
from optimus_menu import OptimusMenu

class GuiDirector(object):
    ######################################################
    # implements Builder pattern as Director
    # creates setup for outer window and orders execution of provided builders
    ######################################################
    __slots__ = ('root', 'logic', 'width', 'height')

    ROWS = [85, 15] #must add to one hundred percent
    COLUMNS = [1, 5, 6] #12 column grid
    # PADDING_PERCENT = .1
    TITLE = 'Data Mining App'
    
    def __init__(self):
        ''' setup for outer gui
        '''
        # self.root = tk.Tk()
        self.root = ThemedTk(theme='breeze') #arc
        self.root.protocol("WM_DELETE_WINDOW", self.closeWindow)

        #confirm window ratios correct
        try:
            GuiDirector._verifyRowsCols()
        except ValueError as err:
            print(str(err)) #show error on exit
            self.closeWindow()
        
        #outerwindow based off desktop
        self.width, self.height = self._windowSetup() 
        self._rowcolSetup() #row col match grid layout
        
        self.logic = GuiLogic(self.root) #create logic for window

        self._setTitleBar()

    def buildFrame(self, builder, name):
        ''' initial setup for individual frame
        Param: 
            builder - abstract builder object GuiBuilder
            name - lower case frame name
        '''
        builder.frameSetup(self.root, self.height, self.width, \
            GuiDirector.ROWS, GuiDirector.COLUMNS)
        builder.addFrame(name) #create frame in root
        builder.frameWidgets() #add widgets
        builder.frameLayout() # widget layout management
        # builder.update() #update root after layout

        #add builder to logic
        self.logic.registerBuilder(builder)
        #additional frame logic executed on creation
        builder.frameLogic(self.logic)

    def loop(self):
        ''' calls tkinter root.mainloop method '''
        self.root.mainloop()

    def closeWindow(self):
        FilesToImages.clearOutputDirectory()
        self.logic.clearMemory()
        self.root.destroy()

    def _windowSetup(self):
        ''' setup for outer window based off user desktop '''

        width = self.root.winfo_screenwidth() - 20
        unclass_titlebar_windowsdash_height = 100 #general subtraction for height
        menu_height = 15
        height = self.root.winfo_screenheight() \
            - unclass_titlebar_windowsdash_height - menu_height
        plus_x, plus_y = 0, 20

        #set new dimensions
        geo_string = "{}x{}+{}+{}".format(width, height, plus_x, plus_y)
        self.root.geometry(geo_string)
        self.root.resizable(False, False) #lock in width and height
        
        return (width, height)

    def _rowcolSetup(self):
        ''' setup for inner row and cols to hold frames '''
        #each row frame weight
        for count, value in enumerate(GuiDirector.ROWS):
            self.root.grid_rowconfigure(count, weight=value, pad=0)
        for count, value in enumerate(GuiDirector.COLUMNS):
            self.root.grid_columnconfigure(count, weight=value, pad=0)

    def _setTitleBar(self):
        ''' set title bar title and image '''
        self.root.title(GuiDirector.TITLE)#set title

        # set optimus menu
        self.logic.optimus_menu = OptimusMenu(self.root, self.logic)

    @staticmethod
    def _verifyRowsCols():
        ''' confirm the following for rows and cols
        - columns add to 12 grids
        - rows add to 100 percent
        Raises: 
            ValueError if fails any test
        '''
        if sum(GuiDirector.ROWS) != 100: #wrong row percent
            raise ValueError('rows should total 100 percent')
        if sum(GuiDirector.COLUMNS) != 12: #not 12 column grid
            raise ValueError('columns should have 12 grids total')