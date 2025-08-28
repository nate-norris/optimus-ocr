import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox #alters
from functools import partial

from scrollbar.label_scroller import LabelScroller

class NewExtractionModal(object):
    ######################################################
    # create an extraction method for OCR
    # will bind to a table and a table can have multiple extractions
    # each exctraction has defined Pages that can be modified
    # logic is caller
    # modal will popup on toplevel of tk root
    ######################################################

    def __init__(self, root, logic):
        ''' 
        Param:
            root - tk root origin
            logic - implement when returning data to caller
        '''
        
        self.top = tk.Toplevel(root)
        self.top.title('New Extraction Method For Table')
        self.top.geometry('400x400')
        self.top.resizable(False, False)

        self.logic = logic

        self.pages = list() #unique pages within an extraction method

        #frame setup
        self.frame = ttk.Frame(self.top)
        self.frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=10, side=tk.TOP)
        #rows
        self.frame.grid_rowconfigure(0, weight=10, pad=0, uniform='row')
        self.frame.grid_rowconfigure(1, weight=15, pad=0, uniform='row')
        self.frame.grid_rowconfigure(2, weight=3, pad=0, uniform='row')
        #columns
        self.frame.grid_columnconfigure(0, weight=1, pad=0, uniform='column')

        self.addWidgets()

    def addWidgets(self):

        # name, table, description frame ---------------------------
        frame1 = tk.Frame(self.frame)
        frame1.grid(row=0, column=0, sticky='nsew', padx=3)
        frame1.grid_columnconfigure(0, weight=40, pad=0, uniform='column')
        frame1.grid_columnconfigure(1, weight=30, pad=0, uniform='column')
        frame1.grid_propagate(False)
        #name
        ttk.Label(frame1, text='Name')\
            .grid(row=0, column=0, sticky='w', pady=(5,0), padx=(5,0))
        self.name_entry = tk.StringVar()
        self.name_entry.set(self.logic.db.recommendedExtractionName())
        ttk.Entry(frame1, textvariable=self.name_entry, width=25)\
            .grid(row=1, column=0, sticky='w', pady=(5,0), padx=(5,0))
        #table
        ttk.Label(frame1, text='Table')\
            .grid(row=2, column=0, sticky='w', pady=(5,0), padx=(5,0))
        self.table_name = tk.StringVar()
        choices = self.logic.db.getTableNames()
        fixed_optionmenu = ttk.OptionMenu(frame1, self.table_name, \
            choices[0], *choices)
        fixed_optionmenu.grid(row=3, column=0, sticky='w', pady=(5,0), padx=(5,0))
        # description
        desc_frame = tk.Frame(frame1)
        desc_frame.grid(row=0, column=1, rowspan=4, sticky='nsew', pady=(5,0), padx=5)
        ttk.Label(desc_frame, text='Description').pack(anchor=tk.W)
        self.description = tk.Text(desc_frame, bg='white', height=5)
        self.description.pack(pady=(5,0))

        #add page frame -------------------------
        frame2 = tk.Frame(self.frame)
        frame2.grid(row=1, column=0, sticky='nsew', padx=3)
        #header frame
        h_f = tk.Frame(frame2)
        h_f.pack(side=tk.TOP, fill=tk.X)
        # header widgets
        self.page_entry = tk.StringVar()
        ttk.Entry(h_f, textvariable=self.page_entry, width=25).pack(side=tk.LEFT, anchor=tk.W, padx=5)
        ttk.Button(h_f, text='Add Page', command=self._addPage) \
            .pack(side=tk.LEFT, anchor=tk.W)
        #scrollbar
        s_f = tk.Frame(frame2, relief=tk.SUNKEN) #scrollbar frame
        s_f.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=(10,0), padx=10)
        self.scroll_pages = LabelScroller(s_f, width=368)
        self.scroll_pages.pack()

        #save frame ----------------------------
        frame3 = tk.Frame(self.frame)
        frame3.grid(row=2, column=0, sticky='nsew')
        save = ttk.Button(frame3, text='Save')
        save.pack(fill=tk.X, padx=40, pady=(10,0))
        save.bind('<Button-1>', self._saveExtraction)

    def _addPage(self):
        ''' add a unique page name for the given extraction
        '''
        page_entry = self.page_entry.get()
        if page_entry == '' or page_entry in self.pages or page_entry == 'Select Page':
            self.page_entry.set('')
            return
        else:
            self.pages.append(page_entry)
            self.scroll_pages.add(page_entry)
            self.page_entry.set('')

    def _saveExtraction(self, event):
        ''' save extraction method with provided pages '''

        def verifyEntries(name, description):
            ''' verify user entered correct info to create extraction
            Param:
                name - (str) name of datatype
                desription - (str) description of datatype
            Returns:
                (bool) True on success, False otherwise
            '''
            #name correct
            name_clear = False
            #name exists or empty or same as drop down menu
            if not self.logic.db.extractionNameExists(name) and name != '' and name != 'Select Extraction':
                name_clear = True
 
            #all correct
            if name_clear and description != '':
                return True
            else:
                return False

        # user entries
        name = self.name_entry.get()
        description = self.description.get('1.0', 'end').strip()

        #verify no issues
        if not verifyEntries(name, description):
            warning = ''
            warning += 'Please fill provide a unique extraction name, and description.\n'
            tkMessageBox.showwarning(title="EXTRACTION ERROR", message=warning, parent=self.top)
            return
        elif len(self.pages) == 0: #user hasnt added any pages
            message = "No extraction pages were added.\n\n"
            message += "Pages will be unique to an extraction method and keep track of locations and datatypes "
            message += "within a document's page that tends to repeat data and its' location.\n"
            message += "Would you like to continue without adding any pages? These can be added at any time."
            yesno = tkMessageBox.askquestion(title='Extraction Pages', message=message, parent=self.top)

            #remove reference from datatype to table columns in table creation
            if yesno == 'no':
                return
        
        #insert into database
        table = self.table_name.get() #will always be set
        table_id = self.logic.db.getTableID(table)
        self.logic.newExtraction(name, description, self.pages, table, table_id)

        self.close() #close the modal
 
    def close(self):
        ''' close the modal '''
        self.top.destroy()


