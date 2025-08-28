import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox
from functools import partial

from scrollbar.reference_datatypes_scroller import ReferenceDatatypesScroller
from scrollbar.bind_column_datatypes_scroller import BindColumnDatatypesScroller

class NewTableModal(object):
    ######################################################
    # create a unique table and store in database
    # table has set columns, column-datatypes, and extraction references (regexes)
    ######################################################

    def __init__(self, root, logic):
        self.top = tk.Toplevel(root)
        self.top.title('New Table')
        self.top.geometry('700x600')
        self.top.resizable(False, False)
        self.logic = logic

        self.frame = ttk.Frame(self.top)
        self.frame.pack(expand=True, fill=tk.BOTH, pady=10, side=tk.TOP)

        self.addWidgets()

    def addWidgets(self):
        #current datatypes that are still referenced
        datatypes = self.logic.db.getAllDatatypes(referenced=True)

        #name description frame
        nd_frame = tk.Frame(self.frame)
        nd_frame.grid_columnconfigure(0, weight=1, pad=0)
        nd_frame.grid_columnconfigure(1, weight=50, pad=0)
        nd_frame.grid_columnconfigure(2, weight=30, pad=0)
        #name
        ttk.Label(nd_frame, text='Table Name').grid(row=0, column=0, sticky='nw')
        self.name_entry = tk.StringVar()
        self.name_entry.set(self.logic.db.recommendedTableName())
        ttk.Entry(nd_frame, textvariable=self.name_entry, width=30)\
            .grid(row=1, column=0, sticky='nw')
        #description
        ttk.Label(nd_frame, text='Table Description')\
            .grid(row=0, column=1, sticky='nw', padx=(20,0))
        description_frame = tk.Frame(nd_frame, height=70)
        description_frame.pack_propagate(False)
        self.description = tk.Text(description_frame, bg='white')
        self.description.pack()
        description_frame.grid(row=1, column=1, sticky='nsew', padx=(20,0))
        nd_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=(10,0))

        #add column and datatype reference frame
        lower_frame = tk.Frame(self.frame)
        lower_frame.grid_columnconfigure(0, weight=90, pad=0)
        lower_frame.grid_columnconfigure(1, weight=60, pad=0)
        lower_frame.grid_rowconfigure(0, weight=1, pad=0)
        lower_frame.pack(side=tk.TOP, expand=True, fill=tk.BOTH, padx=20, pady=10)

        #add and assign column to datatype
        col_frame = tk.Frame(lower_frame)
        col_frame.grid(row=0, column=0, sticky='nsew', pady=10)
        # add new column entry and button
        col_1 = tk.Frame(col_frame)
        self.column_entry = tk.StringVar()
        ttk.Entry(col_1, textvariable=self.column_entry, width=20)\
            .grid(row=0, column=0, sticky='w')
        ttk.Button(col_1, text='Add Column', command=self.addColumn)\
            .grid(row=0, column=1, padx=(5,0), sticky='w')
        col_1.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        #assign column datatype header
        col_2 = tk.Frame(col_frame)
        col_2.grid_columnconfigure(0, weight=50, pad=0)
        col_2.grid_columnconfigure(1, weight=50, pad=0)
        ttk.Label(col_2, text='Column', anchor=tk.W)\
            .grid(row=0, column=0, sticky='nsew', padx=(20,0))
        ttk.Label(col_2, text='Datatype', anchor=tk.W)\
            .grid(row=0, column=1, sticky='nsew')
        col_2.pack(side=tk.TOP, fill=tk.X, pady=(5,0))
        #assign column scrollbar
        col_3= tk.Frame(col_frame)
        dt_names = [x[0] for _, x in datatypes.items()] #datatype selections
        self.column_scroller = BindColumnDatatypesScroller(col_3, 270, dt_names)
        self.column_scroller.pack()
        col_3.pack(side=tk.TOP, expand=True, fill=tk.BOTH, padx=10, pady=(10,0))

        # view datatypes as a reference
        ref_frame = tk.Frame(lower_frame)
        ref_frame.grid(row=0, column=1, sticky='nsew', padx=10, pady=10)
        ttk.Label(ref_frame, text='Datatype Options', anchor=tk.W).pack(side=tk.TOP, fill=tk.X)
        #scrollbar
        self.reference = ReferenceDatatypesScroller(ref_frame, 300)
        #key index, value (name, description) datatypes
        datatypes = self.logic.db.getAllDatatypes(referenced=True)
        for key, val in datatypes.items():
            #add new row to scrollbar
            self.reference.add(key, val[0], val[1])
        self.reference.pack()

        #save table 
        save_frame = tk.Frame(self.frame)
        ttk.Button(save_frame, text='Save', command=self.saveTable).pack(fill=tk.X)
        save_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=(0,10))

    def addColumn(self):
        ''' add a unique table column name for future datatype assignment '''

        column = self.column_entry.get()
        if column == '':
            return
        elif column in self.column_scroller.getAddedColumns():
            message = 'Please provide a unique column name to add \n'
            message += 'the column to the table'
            tkMessageBox.showwarning(title='COLUMN NAME', message=message, parent=self.top)
            return
        else:
            self.column_scroller.add(column) #add to scroller
            self.column_entry.set('') #reset text

    def saveTable(self):
        ''' save the table and all associated data '''
        
        #is name not = '' and already existing in database
        name = self.name_entry.get()
        description = self.description.get('1.0', 'end').strip()
        columns = self.column_scroller.columns

        # determine if errors exist in table creation
        error = False
        if name == '' or self.logic.db.tableNameExists(name):
            error = True
        elif description == '':
            error = True
        elif len(columns) == 0:
            error = True

        # no error in entries
        if error == False:
            #warn user if no datatype binding
            select_list = [x.get() for _, x in columns.items() if x.get() == 'Select']
            if len(select_list) > 0:
                message = 'Warning.\n\n'
                message += 'There are one or more columns that have unassigned datatypes.' 
                message += ' Proceed with table creation?'
                yesno = tkMessageBox.askquestion(title='COLUMN DATATYPE BINDING', message=message, parent=self.top)
                
                if yesno == 'no':
                    return # do not proceed

            #clean column to datatype for database entry
            col_2_dt = dict()
            for col, selection in columns.items():
                dt = selection.get()
                if dt == 'Select':
                    dt = None
                col_2_dt[col] = dt
            
            #insert into database
            self.logic.newTable(name, description, col_2_dt)
            self.close()

        else:
            message = 'Error occured in table creation.\n\n'
            message += 'Please provide a unique table name, a description and ensure all columns have' 
            message += 'an existing datatype assigned. '

            tkMessageBox.showerror(title='TABLE ERROR', message=message, parent=self.top)
            return

    def close(self):
        ''' close the modal '''
        self.top.destroy()