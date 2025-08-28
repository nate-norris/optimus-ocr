import tkinter as tk
from tkinter import ttk as ttk

from scrollbar.py_table_scroller import PyTableScroller

class EnforceDatatypeTableScroller(PyTableScroller):
    ######################################################
    # extension of scroller table for enforcing datatypes
    ######################################################

    def __init__(self, frame, width, height, columns, weightings, widgets, alternates):
        super().__init__(frame, width, height, columns, weightings, widgets, alternates=alternates)
        self.enforced = dict()

    def _addRow(self, row_frame, *args, **kwargs):
        ''' implemented row columns for table scroller '''

        column_id, column_name, datatype_name, datatype_description = \
            args[0], args[1], args[2], args[3]

        space_in_row = 5

        column_frame = tk.Frame(row_frame, bg=self.row_color)
        column_frame.grid(row=0, column=0, padx=1, sticky='nsew')
        tk.Label(column_frame, text=column_name, bg=self.row_color)\
            .pack(expand=True, fill=tk.BOTH, pady=space_in_row)
        
        dtname_frame = tk.Frame(row_frame, bg=self.row_color)
        dtname_frame.grid(row=0, column=1, padx=1, sticky='nsew')
        datatype_supplied = True
        if datatype_name is None: #put this outside here
            datatype_supplied = False
            datatype_name = 'None'
        tk.Label(dtname_frame, text=datatype_name, bg=self.row_color) \
            .pack(expand=True, fill=tk.BOTH, pady=space_in_row)
        
        w=int(self.row_width*self.weightings[2])
        dtdesc_frame = tk.Frame(row_frame, bg=self.row_color)
        dtdesc_frame.grid(row=0, column=2, padx=1, sticky='nsew')
        if not datatype_supplied: #put this outside here
            datatype_description = 'N/A'
        tk.Label(dtdesc_frame, text=datatype_description, bg=self.row_color, wraplength=w-2).\
            pack(expand=True, fill=tk.BOTH, pady=space_in_row)
        
        enf_frame = tk.Frame(row_frame, bg=self.row_color)
        enf_frame.grid(row=0, column=3, padx=1, sticky='nsew')
        val = tk.BooleanVar(value=True)
        check = tk.Checkbutton(enf_frame, text='',  variable=val, bg=self.row_color)
        if not datatype_supplied:
            val.set(False)
            check.configure(state=tk.DISABLED)
        check.pack(expand=True, fill=tk.Y)
        self.enforced[column_id] = val