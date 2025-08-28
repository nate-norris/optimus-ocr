import tkinter as tk
from tkinter import ttk as ttk

from scrollbar.py_scroller import PyScroller

class ReferenceDatatypesScroller(PyScroller):
    ######################################################
    # PyScroller implementation 
    # binding created columns to existing datatypes
    ######################################################

    def __init__(self, frame, width):
        self.width = width
        super().__init__(frame, width=width)

    def _addWidget(self, *args, **kwargs):
        #new row frame parameters
        index, unique_name, description = args[0], args[1], args[2]
        #new row holding widgets in scrollbar
        row_frame = tk.Frame(self.frame, bg='black', bd=1)

        #name
        internal_frame1 = tk.Frame(row_frame, width=self.width*.3) #set width
        internal_label = ttk.Label(internal_frame1, text=unique_name, anchor=tk.W)
        internal_label.pack(fill=tk.BOTH, expand=True, padx=(10,0))
        internal_frame1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        #description
        internal_frame2 = tk.Frame(row_frame, width=self.width*.55) #set width
        internal_label2 = ttk.Label(internal_frame2, text=description, \
            wraplength=self.width*.55, anchor=tk.W, justify=tk.RIGHT)
        internal_label2.pack(fill=tk.BOTH, expand=True)
        internal_frame2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        row_frame.pack(side=tk.TOP, expand=True, fill=tk.X, \
            padx=5, pady=4, ipady=10)

        return