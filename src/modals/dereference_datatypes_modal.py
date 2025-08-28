import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox
from functools import partial

from scrollbar.delete_datatypes_scroller import DeleteDatatypesScroller

class DereferenceDatatypesModal(object):
    ######################################################
    # delete existing datatypes for cleanup, 
    # all tables that have references to a deleted
    # datatype will still retain their reference. 
    # this will only affect the creation of new tables
    ######################################################

    def __init__(self, root, logic):
        self.top = tk.Toplevel(root)
        self.top.title('Dereference Datatypes')
        self.top.geometry('600x600')
        self.top.resizable(False, False)
        self.logic = logic

        self.frame = ttk.Frame(self.top)
        self.frame.pack(expand=True, fill=tk.BOTH, pady=10, side=tk.TOP)

        self.addWidgets()

    def addWidgets(self):

        #header frame
        header_frame = tk.Frame(self.frame)
        #columns
        header_frame.grid_columnconfigure(0, weight=30, pad=0)
        header_frame.grid_columnconfigure(1, weight=55, pad=0)
        header_frame.grid_columnconfigure(2, weight=15, pad=0)
        #widgets in header
        ttk.Label(header_frame, text='NAME', anchor=tk.W)\
            .grid(row=0, column=0, sticky='nsew', padx=(20,0))
        ttk.Label(header_frame, text='DESCRIPTION', anchor=tk.W)\
            .grid(row=0, column=1, sticky='nsew')
        #pack header frame
        header_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(10,0))

        #scrollbar frame holds scroller
        frame_scroller = tk.Frame(self.frame)
        frame_scroller.pack(side=tk.TOP, expand=True, fill=tk.BOTH, padx=10, pady=10)
        #scrollbar
        self.scroller = DeleteDatatypesScroller(frame_scroller, 550)
        #key index, value (name, description) datatypes
        datatypes = self.logic.db.getAllDatatypes(referenced=True)
        for key, val in datatypes.items():
            #add new row to scrollbar
            indv_delete_button = self.scroller.add(key, val[0], val[1])
            #bind delete method to returned button
            indv_delete_button.configure(command=partial(self._dereferenceDatatype, key))
        self.scroller.pack()

    def _dereferenceDatatype(self, key):
        ''' call to database for de-referencing of a datatype
        Param:
            key - (int) datatype_ID of selection in DATATYPES
        '''
        message = 'Proceed with dereferencing?\n\n'
        message += 'This will remove this datatype from binding to any future tables. '
        message += 'All previous tables referencing this datatype will not be affected.'
        yesno = tkMessageBox.askquestion(title='Dereference Datatype', message=message, parent=self.top)

        #remove reference from datatype to table columns in table creation
        if yesno == 'yes':
            self.scroller.deleteWidget(key)
            self.logic.db.dereferenceDatatype(key)