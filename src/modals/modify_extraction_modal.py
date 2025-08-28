import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox #alters
from functools import partial

from scrollbar.modify_page_scroller import ModifyPageScroller

class ModifyExtractionModal(object):
    ######################################################
    # modify a single extraction method for OCR associated to the provided table
    # each exctraction has defined Pages that can be modified
    # logic is caller
    # modal will popup on toplevel of tk root
    ######################################################

    def __init__(self, root, logic, extraction_name, table_name, \
            extraction_description, pages):
        ''' 
        Param:
            root - (tk.Tk) root origin
            logic - (OptimusLogic)implement when returning data to caller
            extraction_name - (str) unique name of extraction
            table_name - (str) table name of extraction is associated to
            extraction_description - (str) extraction description
            pages - (list) of page names. can be empty
        '''
        
        self.top = tk.Toplevel(root)
        self.top.title('Modify Existing Extraction Method')
        self.top.geometry('400x400')
        self.top.resizable(False, False)
        self.logic = logic

        #extraction data
        self.name = tk.StringVar()
        self.name.set(extraction_name)
        self.table = tk.StringVar()
        self.table.set(table_name)
        self.description = extraction_description
        #original unique pages for extraction
        self.pages = pages 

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
        name = ttk.Entry(frame1, textvariable=self.name, width=25)
        name.grid(row=1, column=0, sticky='w', pady=(5,0), padx=(5,0))
        name.bind("<Key>", lambda e: "break")
        #table
        ttk.Label(frame1, text='Table')\
            .grid(row=2, column=0, sticky='w', pady=(5,0), padx=(5,0))
        tname = ttk.Entry(frame1, textvariable=self.table, width=25)
        tname.grid(row=3, column=0, sticky='w', pady=(5,0), padx=(5,0))
        tname.bind("<Key>", lambda e: "break")
        # description
        desc_frame = tk.Frame(frame1)
        desc_frame.grid(row=0, column=1, rowspan=4, sticky='nsew', pady=(5,0), padx=5)
        ttk.Label(desc_frame, text='Description').pack(anchor=tk.W)
        description = tk.Text(desc_frame, bg='white', height=5)
        description.insert(tk.END, self.description)
        description.bind("<Key>", lambda e: "break")
        description.pack(pady=(5,0))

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
        self.scroll_pages = ModifyPageScroller(self.top, s_f, width=340)
        for page in self.pages:
            self.scroll_pages.add(page)
        self.scroll_pages.pack()

        #save frame ----------------------------
        frame3 = tk.Frame(self.frame)
        frame3.grid(row=2, column=0, sticky='nsew', padx=30, pady=(10,0))
        frame3.grid_columnconfigure(0, weight=40, pad=0, uniform='column')
        frame3.grid_columnconfigure(1, weight=30, pad=0, uniform='column')
        frame3.grid_propagate(False)
        ttk.Button(frame3, text='Modify', command=self._modifyExtraction) \
            .grid(row=0, column=0, padx=(0,5), sticky='ew')
        ttk.Button(frame3, text='Delete All', command=self._deleteExtraction) \
            .grid(row=0, column=1, sticky='ew')

    def _addPage(self):
        ''' add a unique page name for the given extraction
        '''
        page_entry = self.page_entry.get()
        if page_entry != '':
            self.scroll_pages.add(page_entry)
        
        self.page_entry.set('')

    def _modifyExtraction(self):
        ''' user chose to just modify extraction '''
        all_pages = self.scroll_pages.getPages()
        # every page not in original list
        added = [page for page in all_pages if page not in self.pages]
        # every page removed from original list
        deleted = [page for page in self.pages if page not in all_pages]
        
        #every page that was cleared and in original list: new adds are already clear
        cleared = [page for page in self.scroll_pages.getCleared() if page in self.pages]

        self.logic.updateExtractions(self.name.get(), added, deleted, cleared)

        self.close() #close the modal

    def _deleteExtraction(self):
        ''' user chose to remove all data for extraction '''
        message = "Are you sure?\n\n"
        message += "This will delete all data associated to the extraction including boundary locations and pages."
        yesno = tkMessageBox.askquestion(title='Delete Extraction', message=message, parent=self.top)

        #remove reference from datatype to table columns in table creation
        if yesno == 'no':
            return

        self.logic.deleteExtraction(self.name.get())

        self.close() #close the modal
 
    def close(self):
        ''' close the modal '''
        self.top.destroy()


