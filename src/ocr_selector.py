import tkinter as tk
from tkinter import ttk as ttk

class OCRSelector(ttk.Frame):
    ######################################################
    # Tkinter Canvas selection widget. 
    # will return the a selected rectangle box pixels
    # can enable or disable to not allow on canvase
    # Includes crosshairs and outer selection rectangles
    ######################################################

    def __init__(self, canvas, report_method):
        ''' 
        Param: 
            canvas - tk.Canvas to select within
            report_method - external method call to report final selection
                if a get method were called it would not notify at the time of releasing
        '''
        self.canvas = canvas
        self.reporter = report_method
        self.canv_width = int(self.canvas.cget('width'))
        self.canv_height = int(self.canvas.cget('height'))

        self.start = self.end = None #start and end point
        self.selecting = self.finalized = False #stages of selection
        self.enabled = False #external source allow tool to be used
        self.begin_id, self.moved_id, self.final_id = None, None, None #event callback ids

        # Create canvas cross-hair lines.
        xhair_opts = dict(dash=(3, 2), fill='black', state=tk.HIDDEN)
        self.lines = (self.canvas.create_line(0, 0, 0, self.canv_height, **xhair_opts),
                      self.canvas.create_line(0, 0, self.canv_width,  0, **xhair_opts))
        # Options for areas outside rectanglar selection.
        select_opts1 = dict(dash=(2, 2), stipple='gray25', fill='#0033cc',
                          outline='', state=tk.HIDDEN)
        # Separate options for area inside rectanglar selection.
        select_opts2 = dict(dash=(2, 2), fill='', outline='', state=tk.HIDDEN)

        # Initial extrema of inner and outer rectangles.
        imin_x, imin_y,  imax_x, imax_y = 0, 0,  1, 1
        omin_x, omin_y,  omax_x, omax_y = 0, 0,  self.canv_width, self.canv_height

        self.rects = (
            # Area *outside* selection (inner) rectangle.
            self.canvas.create_rectangle(omin_x, omin_y,  omax_x, imin_y, **select_opts2),
            self.canvas.create_rectangle(omin_x, imin_y,  imin_x, imax_y, **select_opts2),
            self.canvas.create_rectangle(imax_x, imin_y,  omax_x, imax_y, **select_opts2),
            self.canvas.create_rectangle(omin_x, imax_y,  omax_x, omax_y, **select_opts2),
            # Inner rectangle.
            self.canvas.create_rectangle(imin_x, imin_y,  imax_x, imax_y, **select_opts1)
        )

        # self.autodraw() #event binders

    def enable(self, decision=True):
        ''' turns ocr selector off or on
        Param: decision - boolean to turn on or off
        '''
        self.enabled = decision
        if self.enabled:
            self.autodraw()
        else:
            self.removedraw()

    def autodraw(self):
        '''button binding for selectors '''
        self.begin_id = self.canvas.bind("<Button-1>", self.begin)
        self.moved_id = self.canvas.bind("<B1-Motion>", self.moved)
        self.final_id = self.canvas.bind("<ButtonRelease-1>", self.reportFinalSelection)
        # self.canvas.bind("<Button-3>", self.reset)

    def removedraw(self):
        if self.begin_id and self.moved_id and self.final_id:
            self.canvas.unbind("<Button-1>", self.begin_id)
            self.canvas.unbind("<B1-Motion>", self.moved_id)
            self.canvas.unbind("<ButtonRelease-1>", self.final_id)

    def begin(self, event):
        ''' initiates canvas selection '''
        if not self.selecting and not self.finalized and self.enabled:
            self.selecting = True #left clicked
            self.start = (event.x, event.y)  # Remember position (no drawing).
            self.end = self.start #begin in same location
            self._updateLocations(event)
            
            #show canvas selection objects
            self.canvas.itemconfigure(self.lines[0], state=tk.NORMAL)
            self.canvas.itemconfigure(self.lines[1], state=tk.NORMAL)
            for rect in self.rects:  # Make sure all are now visible.
                self.canvas.itemconfigure(rect, state=tk.NORMAL)

    def moved(self, event):
        ''' continues selection until left click released '''
        if self.selecting and not self.finalized and self.enabled: #left clicked and haven't released
            if not (event.x > self.canv_width or event.y > self.canv_height):
                self.end = (event.x, event.y)
                self._updateLocations(event)

    def finalSelection(self):
        ''' left mouse clicked released and can no longer move selection '''
        if self.enabled:
            self.selecting = False #can click, cannot move
            self.finalized = True #end of selection
                
            self.canvas.itemconfigure(self.lines[0], state=tk.HIDDEN) #hide lines
            self.canvas.itemconfigure(self.lines[1], state=tk.HIDDEN)
    
    def reset(self):
        ''' allows new selection '''
        if self.enabled:
            self.start = self.end = None
            self.selecting = self.finalized =  False

            for rect in self.rects: #hide rects
                self.canvas.itemconfigure(rect, state=tk.HIDDEN)

    def getSelection(self):
        ''' Returns tuple of start and end selection points '''
        return (self.start, self.end)

    def _updateLocations(self, event):
        # Update cross-hair lines.
        self.canvas.coords(self.lines[0], event.x, 0, event.x, self.canv_height)
        self.canvas.coords(self.lines[1], 0, event.y, self.canv_width, event.y)

        # Current extrema of inner and outer rectangles.
        imin_x, imin_y,  imax_x, imax_y = (min((self.start[0], self.end[0])), min((self.start[1], self.end[1])),
                max((self.start[0], self.end[0])), max((self.start[1], self.end[1])))
        omin_x, omin_y,  omax_x, omax_y = 0, 0,  self.canv_width, self.canv_height

        # Update coords of all rectangles based on these extrema.
        self.canvas.coords(self.rects[0], omin_x, omin_y,  omax_x, imin_y),
        self.canvas.coords(self.rects[1], omin_x, imin_y,  imin_x, imax_y),
        self.canvas.coords(self.rects[2], imax_x, imin_y,  omax_x, imax_y),
        self.canvas.coords(self.rects[3], omin_x, imax_y,  omax_x, omax_y),
        self.canvas.coords(self.rects[4], imin_x, imin_y,  imax_x, imax_y),

    def reportFinalSelection(self, event):
        '''notify external source of final selection '''
        self.finalSelection() #set the selection
        selection = self.getSelection() #get the selection
        self.reset() #reset ocr selector
        self.reporter(selection) #send to caller
