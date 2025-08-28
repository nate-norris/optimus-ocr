import tkinter as tk
from tkinter import ttk as ttk

from scrollbar.py_scroller import PyScroller

class DeleteDatatypesScroller(PyScroller):
    ######################################################
    # PyScroller implementation for dereferencing of optimus datatypes
    # previous tables associated to a datatype will be unaffected
    ######################################################

    def __init__(self, frame, width):
        self.width = width
        super().__init__(frame, width=width)
        #reference frames for unpacking
        self.frames = dict()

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
            wraplength=self.width*.55, anchor=tk.W, justify=tk.CENTER)
        internal_label2.pack(fill=tk.BOTH, expand=True)
        internal_frame2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        #delete button
        internal_frame3 = tk.Frame(row_frame, width=self.width*.15) #set width
        internal_button = ttk.Button(internal_frame3, text='Remove')
        internal_button.pack(padx=(0,10), side=tk.RIGHT, anchor=tk.CENTER)
        internal_frame3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        #pack row, save frame reference, return button
        row_frame.pack(side=tk.TOP, expand=True, fill=tk.X, \
            padx=5, pady=4, ipady=10)
        self.frames[index] = row_frame
        return internal_button #return to caller for event binding

    def deleteWidget(self, *args):
        ''' remove tk Frame from scrollbar after deleting '''
        index = args[0]
        self.frames[index].pack_forget()
        del self.frames[index]

        self._refresh()