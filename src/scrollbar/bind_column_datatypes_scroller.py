import tkinter as tk
from tkinter import ttk as ttk
from functools import partial

from scrollbar.py_scroller import PyScroller

class BindColumnDatatypesScroller(PyScroller):
    ######################################################
    # PyScroller implementation for binding created columns to existing datatypes
    ######################################################

    def __init__(self, frame, width, datatypes):
        ''' initilize scrollbar for binding columns to datatypes
        Param:
            frame - tkinter Frame which scrollbar resides in
            width - set fill width (tkinter wont update so manually pass)
            datatypes - (list) of unique datatype name options
        '''
        self.width = width
        super().__init__(frame, width=width)

        #datatype selection options
        self.datatypes = ['Select',] + datatypes
        #key: column name, value = tk.StringVar for selection
        self.columns = dict()
        self.frames = dict() # delete columns
        self.deleting_column = None #currently right clicked column
        self.delete_popup = tk.Menu(self.main_frame, tearoff=0)
        self.delete_popup.add_command(label='Delete', command=self.deleteWidget)

    def _addWidget(self, *args, **kwargs):
        #new row frame parameters
        column_name = args[0] #key for row
        #new row holding widgets in scrollbar
        row_frame = tk.Frame(self.frame, bg='black', bd=1)

        #column name
        internal_frame1 = tk.Frame(row_frame, width=self.width*.4) #set width
        internal_label = ttk.Label(internal_frame1, text=column_name, \
            wraplength=self.width*.4, anchor=tk.W, justify=tk.LEFT)
        internal_label.pack(fill=tk.BOTH, expand=True, padx=(10,0))
        internal_frame1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        #datatype selection optionmenu
        internal_frame3 = tk.Frame(row_frame, width=self.width*.6) #set width
        datatype_selection = tk.StringVar()#saves selection
        option_menu = ttk.OptionMenu(internal_frame3, datatype_selection, \
            self.datatypes[0], *self.datatypes)
        # option_menu.bind('<Configure>', partial(self._datatypeSelected, column_name))
        option_menu.pack(padx=(0,10), side=tk.RIGHT, anchor=tk.CENTER)
        internal_frame3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        #allow deletion on right click of row
        internal_label.bind('<Button-3>', partial(self._revealPopup, column_name))
        internal_frame3.bind('<Button-3>', partial(self._revealPopup, column_name))
        #pack row
        row_frame.pack(side=tk.TOP, expand=True, fill=tk.X, \
            padx=5, pady=4, ipady=10)
        #save column frame for dereerencing
        self.frames[column_name] = row_frame
        #save column datatype selection for table creation
        self.columns[column_name] = datatype_selection

        return

    def _revealPopup(self, key, event):
        # save column reference
        self.deleting_column = key
        # reveal the popup
        self.delete_popup.post(event.x_root, event.y_root)

    def getAddedColumns(self):
        return self.columns.keys()

    def deleteWidget(self, *args):
        ''' not implemented '''
        # store and reset deleting column
        index = self.deleting_column
        self.deleting_column = None

        #remove from column memory
        del self.columns[index]
        #remove from scrollbar
        self.frames[index].pack_forget()
        del self.frames[index]
        self._refresh()