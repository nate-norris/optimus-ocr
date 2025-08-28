import tkinter as tk
from functools import partial

from gui_customization import GuiColors
from scrollbar.py_table_scroller import PyTableScroller

class ExtractionSelectionTableScroller(PyTableScroller):
    ######################################################
    # extraction selection
    ######################################################

    def __init__(self, frame, width, height, columns, weightings, widgets, reporter, alternates=[]):
        super().__init__(frame, width, height, columns, weightings, widgets, alternates=alternates)
        self.logged_extractions = dict()
        self.report_method = reporter
        self.last_selected = None

    def _addRow(self, row_frame, *args, **kwargs):
        ''' implemented row columns for table scroller '''

        extraction_id, extraction_name, extraction_description, is_logged = \
            args[0], args[1], args[2], args[3]

        space_in_row = 5

        column_frame = tk.Frame(row_frame, bg=self.row_color)
        column_frame.grid(row=0, column=0, padx=1, sticky='nsew')
        a = tk.Label(column_frame, text=extraction_name, bg=self.row_color)
        a.pack(expand=True, fill=tk.BOTH, pady=space_in_row)
        
        w=int(self.row_width*self.weightings[1])
        dtdesc_frame = tk.Frame(row_frame, bg=self.row_color)
        dtdesc_frame.grid(row=0, column=1, padx=1, sticky='nsew')
        b = tk.Label(dtdesc_frame, text=extraction_description, bg=self.row_color, wraplength=w-2)
        b.pack(expand=True, fill=tk.BOTH, pady=space_in_row)
        
        # add a button needs internal frame
        enf_frame = tk.Frame(row_frame, bg=self.row_color)
        enf_frame.grid(row=0, column=2, padx=1, sticky='nsew')
        enf_frame.grid_rowconfigure(0, weight=1, pad=0)
        enf_frame.grid_columnconfigure(0, weight=1, pad=0)
        # internal frame
        enf_frame2 = tk.Frame(enf_frame, bg=self.row_color, height=10)
        enf_frame2.grid(row=0, column=0, sticky='ew', pady=space_in_row)
        c = tk.Button(enf_frame2, text='Select', height=1, bg=GuiColors.GREY, disabledforeground='red')
        c.pack()

        if not is_logged:
            a.configure(fg='red')
            b.configure(fg='red')
            c.configure(state=tk.DISABLED)
        else:
            c.configure(command=partial(self._selectedRow, extraction_id, c))

    def _selectedRow(self, extraction_id, button):
        #swap last selected button
        if self.last_selected:
            self.last_selected.configure(bg=GuiColors.GREY)
        button.configure(bg=GuiColors.AMBER)
        self.last_selected = button

        self.report_method(extraction_id)