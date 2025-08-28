import tkinter as tk

from scrollbar.py_scroller import PyScroller

class LabelScroller(PyScroller):
    ######################################################
    # PyScroller implementation for labels with text
    ######################################################

    def __init__(self, frame, width=None):
        super().__init__(frame, width=width)
        self.text = list()
        # self.labels = dict()#stores button objects

    def _addWidget(self, *args, **kwargs):

        text= args[0]
        self.text.append(text)
        #add label to frame
        l = tk.Label(self.frame, text=text, padx=0, compound=tk.TOP, bg='white', bd=0) 
        l.pack(anchor=tk.CENTER, pady=(0,4), padx=2, fill=tk.X)

        return l #return to caller