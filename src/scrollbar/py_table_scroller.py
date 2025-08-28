import tkinter as tk
from tkinter import ttk as ttk
from tkinter import font
from abc import ABCMeta, abstractmethod

class PyTableScroller(object):
    ######################################################
    # abstract scroller objects allows extensions for table
    # only requires frame that scroller is being placed in
    # only scrolls in Y direction
    ######################################################
    __metaclass__ = ABCMeta
    HEADER_HEIGHT = 30
    SCROLLER_WIDTH = 17
    COLOR_1 = '#DCDCDC' #alternating row colors
    COLOR_2 = '#C0C0C0'

    def __init__(self, main_frame, width, height, columns, weightings, widgets, alternates=list()):
        ''' create scroller object
        Param: 
            main_frame - (tk.Frame) that scroller will be in
        '''
        def createHeaderFrame(frame, width):
            
            header_color = '#595959'
            myfont = font.Font(family='Helvetica',size=10, weight='bold')
            border_space = 5
            scroll_header_frame = tk.Frame(frame, width=width, height=PyTableScroller.HEADER_HEIGHT)
            scroll_header_frame.pack_propagate(False)

            #space in header before main columns
            tk.Frame(scroll_header_frame, bg=header_color, width=border_space,\
                height=PyTableScroller.HEADER_HEIGHT).pack(side=tk.LEFT)

            # main column frame adjusted for scroller to the right
            adjusted_width = width - PyTableScroller.SCROLLER_WIDTH - (border_space*2)
            columns_frame = tk.Frame(scroll_header_frame, bg=header_color, width=adjusted_width, \
                height=PyTableScroller.HEADER_HEIGHT)
            columns_frame.pack_propagate(False)

            for i, text in enumerate(self.columns):
                weight = self.weightings[i]
                col = tk.Frame(columns_frame, bg=header_color, width=int(adjusted_width*weight), \
                    height=PyTableScroller.HEADER_HEIGHT)
                col.pack_propagate(False)
                col.pack(side=tk.LEFT)
                tk.Label(col, text=text, bg=header_color, fg='white', font=myfont) \
                    .pack(pady=5) #standard label height is 20
            columns_frame.pack(side=tk.LEFT)

            #space in header after main columns
            tk.Frame(scroll_header_frame, bg=header_color, width=PyTableScroller.SCROLLER_WIDTH+border_space+2,\
                height=PyTableScroller.HEADER_HEIGHT).pack(side=tk.LEFT)
            
            return scroll_header_frame

        if len(columns) != len(weightings) or len(columns) != len(widgets):
            return
        elif len(alternates) > 0:
            if len(columns) != len(alternates):
                return

        self.columns = columns
        self.weightings = weightings
        self.widgets = widgets
        self.alternates = alternates
        self.row_color = PyTableScroller.COLOR_1 #start out row on first color

        # create table header
        self.scroll_header_frame = createHeaderFrame(main_frame, width)

        # create table body
        height = height - PyTableScroller.HEADER_HEIGHT
        self.scroll_body_frame = tk.Frame(main_frame, width=width, height=height)
        self.scroll_body_frame.pack_propagate(False)

        #frame to left of scrollbar
        f = tk.Frame(self.scroll_body_frame, bg='white', width=width-PyTableScroller.SCROLLER_WIDTH, \
            height=height, bd=1)
        f.pack_propagate(False)
        f.pack(side=tk.LEFT)
        self.canvas = tk.Canvas(f, bg='white')
        #scrollbar
        self.scrollbar = ttk.Scrollbar(self.scroll_body_frame, command=self.canvas.yview)
        #bind canvas to scrollbar
        self.canvas.configure(yscrollcommand=self.scrollbar.set)#assign scrollbar
        
        # put frame window in canvas
        self.row_width = width - PyTableScroller.SCROLLER_WIDTH - 6 #offset for border and scroller to right
        self.canvas_frame = tk.Frame(self.canvas, width=self.row_width) #no height since modify as rows added
        # 2 offset for border
        self.canvas.create_window((2,2), window=self.canvas_frame, anchor='nw') 
 
    def pack(self):
        self.scroll_header_frame.pack(side=tk.TOP, anchor=tk.W)
        self.scroll_body_frame.pack(side=tk.TOP)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def addRow(self, *args, **kwargs):
        ''' public method to add row
        Param: args and kwargs depending on need
        Returns: user object
        '''
        def swapRowColors():
            if self.row_color == PyTableScroller.COLOR_1:
                self.row_color = PyTableScroller.COLOR_2
            else:
                self.row_color = PyTableScroller.COLOR_1
        
        space_between_rows = 2
        row_frame = tk.Frame(self.canvas_frame, bg='white', width=self.row_width, pady=space_between_rows)
        for i, weight in enumerate(self.weightings):
            row_frame.grid_columnconfigure(i, weight=int(weight*100), pad=0, \
                minsize=int(self.row_width*weight))
        row_frame.grid_rowconfigure(0, weight=1, pad=0, minsize=20)
                
        self._addRow(row_frame, *args, **kwargs)#add widget
        row_frame.pack()
        self._refresh()#refresh the main frame and scroll area
        swapRowColors() #next row different color 


    @abstractmethod
    def _addRow(self, *args, **kwargs):
        '''implement to add custom widget '''
        pass

    @abstractmethod
    def getRow(self, *args):
        ''' implement to retrieve scrollbar objects off user logic '''
        pass

    @abstractmethod
    def deleteRow(self, *args):
        ''' implement to delete stored row '''
        pass

    def _refresh(self):
        ''' will update scroll area after widgets are added '''
        #update as it would ordinarily only occur after the next refresh
        self.scroll_body_frame.update()
        self.scroll_body_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))
