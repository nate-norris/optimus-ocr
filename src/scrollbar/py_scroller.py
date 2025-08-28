
import tkinter as tk
from tkinter import ttk as ttk
from abc import ABCMeta, abstractmethod

class PyScroller(object):
    ######################################################
    # abstract scroller objects allows extensions for unique widgets and logic
    # only requires frame that scroller is being placed in
    # only scrolls in Y direction
    ######################################################
    __metaclass__ = ABCMeta

    def __init__(self, main_frame, width=None):
        ''' create scroller object
        Param: 
            main_frame - (tk.Frame) that scroller will be in
            color - background color for scroller
        '''
        self.main_frame = main_frame#keep reference for updating the scrollregion

        self.canvas = tk.Canvas(self.main_frame, bg='white')
        self.scrollbar = ttk.Scrollbar(self.main_frame, command=self.canvas.yview)
        
        self.canvas.configure(yscrollcommand = self.scrollbar.set)#assign scrollbar
        
        #put frame window in canvas
        self.frame = tk.Frame(self.canvas, bg='white')
        if width is None:
            width = self.canvas.winfo_width()-2 #this should work but doesnt
        self.canvas.create_window((0,0), window=self.frame, anchor='nw', width=width)    

    def pack(self):
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def add(self, *args, **kwargs):
        ''' public method to add widgets
        Param: args and kwargs depending on need
        Returns: widget object
        '''
        widget = self._addWidget(*args, **kwargs)#add widget
        self._refresh()#refresh the main frame and scroll area
        return widget

    @abstractmethod
    def _addWidget(self, *args, **kwargs):
        '''implement to add custom widget '''
        pass

    @abstractmethod
    def getWidget(self, *args):
        ''' implement to retrieve widget off user logic '''
        pass

    @abstractmethod
    def deleteWidget(self, *args):
        ''' implement to delete stored widget '''
        pass

    def _refresh(self):
        ''' will update scroll area after widgets are added '''
        #update as it would ordinarily only occur after the next refresh
        self.main_frame.update()
        self.main_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))