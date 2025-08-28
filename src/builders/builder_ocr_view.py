import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox
from functools import partial

from builders.builder_abstract import AbsFrameBuilder
from gui_customization import GuiColors, GuiFonts

from table.optimus_table import OptimusTable
from iterator import BlockWordIterator
from extraction_logging.block_data_logger import BlockDataLogger

class OCRViewBuilder(AbsFrameBuilder):
    ######################################################
    #
    # builder pattern implemented for tab inside NotebookViewBuilder
    # displays iterating of a working image data for extraction
    # allows binding of iterated data to a table by selected column and row
    # any column with an associated datatype will return regexes for higher priority
    #
    ######################################################

    def frameSetup(self, root, screen_height, screen_width, row_weightings, col_weightings):
        self.root = root
        self.fonts = GuiFonts(self.root) #builders have access to colors
        self.height = screen_height
        self.header_height = None
        self.width = screen_width

        self.table = None #store dataframe
        self.table_info = None #access column info
        self.iterator = BlockWordIterator(self)#iterate block data
        self.extraction_data = None
        
        self.iterating_word = None #block_data.Word

    def addFrame(self, name):
        self.frame = tk.Frame(self.root, name=name, padx=4)

    def frameLogic(self, logic):
        self.logic = logic
        self.logger = BlockDataLogger(db=self.logic.db)

        # verify unique page boundaries for this session
        self.page_images = dict()

    # table methods ----------------------------------------
    def initializeTable(self, table_name):
        ''' setup the GUI and table for a new initialized table
        Param:
            table_name - (string) unique name associated to a table
        '''
        # determine how to proceed with displaying table
        prev_name = self.table.table_name
        if prev_name == table_name:
            return #initializing same table
        elif prev_name != None: #setting a new table
            #previous table check if clear okay by popup
            proceed = self.table.clearTable()
        else:
            # no previous table so proceed
            proceed = True

        if proceed:
            #get table data
            t_id = self.logic.db.getTableID(table_name)
            description = self.logic.db.getTableDescription(t_id)
            # tuple of lists ..[column_id, column_name, datatype_id, regular expressions (list), datatyename]
            self.table_info = self.logic.db.getTableDataByTableID(t_id)
            
            #update header values
            self.table_displayed.set(table_name)
            self.updateColumn('')

            #populate OptimusTable, row will be set to 1
            self.table.resetTable(t_id, table_name, description, self.table_info)

            #populate extraction options
            self.updateExtractionOptions()

    def clearTable(self):
        ''' clear current table as well as extraction logging for the selected table if any were set '''
        self.table.blankTableData() #reset optimus data
        #clear on screen table without confirming clear
        self.table.clearTable(bypass=True)

        #extraction iterating GUI options
        self.table_displayed.set('')
        self.updateExtractionOptions()

    def updateRow(self, row):
        ''' update gui row index selected
        row is 1 by default
        Param:
            row - int of row selected
        '''
        row = str(row)
        if self.row.get() != row: #update if not current row
            self.row.set(row)

        self._updateOverwritingRowColumn()

    def updateColumn(self, column):
        ''' update gui column name selected and datatype associated
        column is empty by default: ""
        Param:
            column - string of column name
        '''
        column = str(column)

        if self.column.get() == column: #same column selected
            return

        #update column GUI header
        self.column.set(column) 
        #update datatype header and data change
        table_name = self.table_displayed.get()
        if table_name != '' and column != '': #table and column set
            #get and set datatype name
            dt_name = self.logic.db.getDatatypeNameByTableColumn(table_name, column)
            if dt_name:
                self.datatype.set(dt_name)

                # update datatypes and canvas of column selection
                self.updateColumnRegs(column=column)
            else:
                self.datatype.set('Not Assigned')

        else: # no column selected
            self.datatype.set('')
        
        self._updateOverwritingRowColumn()

    def updateColumnRegs(self, column=None):
        ''' update objects of a match provided columns regular expressions
        Param:  
            column - (str) column name unique for current table
            can be supplied or grabbed from current column
        '''
        # set appropriapiate column value
        if not column or column == '':
            column = self.column.get()
            if column == '':
                return
        regs = self.table.getColumnRegexes(column)
        self.logic.matchRegularExpressions(regs)

    # iterating methods -------------------------------------------------------------

    def setLastWordText(self, word_text):
        ''' display last text selected 
        Param: word_text (str)
        '''
        self.last_text.set(word_text)

    def setIteratingWordText(self, word_text):
        ''' display iterating text selected 
        Param: word_text (str)
        '''
        self.iterating_text.set(word_text)

    def iterateMethod(self, iteratorMethod):
        ''' call any method passed from iterator object and 
        return previous/current block and word for update to image canvas rectangles
        Param:
            iteratorMethod - (method) of BlockWordIterator
        '''
        #previous and current block and word
        prev, current = iteratorMethod() #call passed method
        self.logic.builders['image'].setIteratingBlockWord( \
            prev[0], prev[1], current[0], current[1])
        # set iterating text if word is available
        if current[1]:
            self.iterating_word = current[1]
            self.setIteratingWordText(self.iterating_word.text)
        else:
            self.iterating_word = None
            self.setIteratingWordText('')

    # extraction methods ----------------------------------------

    def _updateOverwritingRowColumn(self):
        ''' notify user if they are overwriting a prevous boundary
        this will apply to given row/col cell within a table and extraction
        various pages will overwrite if inserting in the same cell
        '''
        column = self.column.get() #can be ''
        row = self.row.get() # can be ''
        extraction_name = self.extraction.get()
        if row == '' or column == '' or extraction_name == 'Select Extraction' or \
            not self.is_logging.get():
            self.overwriting.configure(font=self.fonts.FONT10, fg='black')
            return


        # get required data to determine if existing entry
        extraction_id = self.logic.db.getExtractionID(extraction_name)
        column_id = [x for x in self.table_info if x[1] == column][0][0]

        #id or None
        page_word_boundary_id = self.logic.db.getPageBoundaryIdAtInsertion(\
            int(row), column_id, extraction_id)
        if page_word_boundary_id is not None:
            self.overwriting.configure(font=self.fonts.FONT10B, fg='red')
        else:
            self.overwriting.configure(font=self.fonts.FONT10, fg='black')

    
    def updateExtractionOptions(self):
        ''' update extraciton data whenever possibly modified '''
        # current data for extraction
        self.extraction_data = self.logic.db.getExtractionTopData()

        if self.extraction_data:
            #reset drop downs
            self._updateExtractionMenu() #reset extraction options
            self._updatePageMenu(None) # reset page options, pass no event

    def pageHasBeenCleared(self, page_id):
        ''' update page state if it has been cleared 
        Param:
            page_id - (int)
        '''
        if page_id in self.page_images.keys():
            self.page_images[page_id][1] = None

    def _updateExtractionMenu(self):
        ''' update extraction options drop down menu for the selected table '''
        table_name = self.table_displayed.get()
        choices = ['Select Extraction']

        if table_name != '' and self.extraction_data: # table selected add options
            table_extractions = [k for k, v in self.extraction_data.items() if v[0] == table_name]
            choices += table_extractions

        # set next selection 
        option = self.extraction.get()
        if len(choices) == 1:
            self.extraction.set('Select Extraction') #no choices default set
        elif option != 'Select Extraction': #choices already, confirm still existing
            try:
                #confirm option exists and set
                _ = self.extraction_data[option]
                #passed test do nothing as already set and existing
            except KeyError:
                #key not in data, set default
                self.extraction.set('Select Extraction')

        self.extraction_menu.pack_forget() #remove optionmenu
        self.extraction_menu = ttk.OptionMenu(self.eov2_1, self.extraction, \
            self.extraction.get(), *choices, command=self._updatePageMenu)
        self.extraction_menu.pack(fill=tk.X, expand=True) #repack optionmenu
        
    def _updatePageMenu(self, event):
        ''' update tk OptionMenu for pages associated to the selected extraction method
        Only extraction methods for the current table can be selected
        called upon extraction option selected
        Param: event - tk Event or None as not used
        '''
        choices = ['Select Page'] #standard empty choice
        #add additional choices
        extraction_name = self.extraction.get()

        #an extraction with possible page options exists
        if extraction_name != 'Select Extraction':
            extraction_pages = self.extraction_data[extraction_name][3]
            # append if items exist
            if len(extraction_pages) > 0:
                choices += extraction_pages
            # verify selected page is currently in extraction 
            # its possible there are duplicate page names within different table extractions
            if self.page.get() not in extraction_pages: #check not removed
                self.page.set('Select Page')
        else: #reset page no extractions
            self.page.set('Select Page')

        self.page_menu.pack_forget()
        self.page_menu = ttk.OptionMenu(self.eov2_2, self.page, self.page.get(), *choices, \
            command=self._verifyLogging)
        self.page_menu.pack(fill=tk.X, expand=True)
        
        self._verifyLogging(None) #update if the user is logging
        #update current page options for boundary checks

    def _addPageLogInfo(self):
        ''' update page and working image data for extraction
        based off the users current extraction selections
        '''
        page_id = self._getPageID() #None or current page id
        # new page entry for session, dont update if already set
        if page_id and page_id not in self.page_images.keys():
            self.page_images[page_id] = [None, None]
        
        #working image set
        if self.logic.wi:
            self.updateImageLogInfo(self.logic.wi.index, self.logic.wi.block_data)

    def updateImageLogInfo(self, wi_id, block_data):
        ''' determine if user should verify page boundaries, sets self._check_page_boundaries Bool
        Param:
            wi_id - (int)
        '''

        page_id = self._getPageID() #None or current page id
        # ensure index to update page_images
        if page_id is None:
            return

        #page id key will exist in page_images
        self.page_images[page_id][0] = wi_id #overwrite previous wi
        # block data match: None if no data logged, True if match, False if not match
        if block_data:
            image_blocks = block_data.data #blocks in image
            if not self.logger.pageHasBeenLogged(page_id): #no data
                self.page_images[page_id][1] = None
            elif self.logger.isPageMatchingBlocks(page_id, image_blocks): #blocks match
                self.page_images[page_id][1] = True
            else: #blocks dont match
                self.page_images[page_id][1] = False
        else: #not been ocrd
            self.page_images[page_id][1] = None

    def _verifyLogging(self, event):
        ''' deselect logging option if there is any change in extraction or page options
        that would make the extraction unable to log
        Param:
            event - tk Event or (None)
        '''

        #verify logging option selected or not
        if self.extraction.get() == 'Select Extraction' or \
            self.page.get() == 'Select Page':
            self.is_logging.set(False)
        
        #update data for logging
        self._addPageLogInfo()
        self._updateOverwritingRowColumn()

    def _getPageID(self):
        ''' get the page id from the current users selections
        Returns:
            (int) if page id exists or (None)
        '''
        e_name, p_name = self.extraction.get(), self.page.get()
        if e_name != 'Select Extraction' and p_name != 'Select Page':
            return self.logic.db.getExtractionPageIDByName(e_name, p_name)
        else:
            return None

    # data insertion -------------------------------------------

    def insertCellData(self):
        ''' insert string into a table cell at current iteration
        update iterating objects appropriately for next insertion
        log boundaries when appropriate
        '''

        #verify table, column, and iterating Word present
        text, column = self.iterating_text.get(), self.column.get()
        if text == '' or column == '':
            return #no insertions and no image to extract from
        #if column selected then row will have value not ''
        row = int(self.row.get())

        #log boundaries for the current page
        if self.is_logging.get():
            page_id = self._getPageID() #current page id
            # blocks in current image that has been ocrd
            ocrd_image_blocks = self.logic.wi.block_data.data #ordereddict

            if self.page_images[page_id][1] is None:
                self.logger.logBlocksBoundaries(page_id, ocrd_image_blocks) #save block recognition
                self.logger.logPageImage(page_id, self.logic.wi.tiff.clone()) #reference thumbnail
                self.page_images[page_id][1] = True #set to now matching for current setup
            elif self.page_images[page_id][1] == False:
                message = 'Warning.\n\n'
                message += 'It appears the layout of the selected image is different from the one previously logged.' 
                message += ' It is possible the previous image layout was slightly different.\n'
                message += 'Do you wish to reset the layout for the current page? Cancelling will not log the iterating word.'
                yesnocancel = tkMessageBox.askyesnocancel(title='Page Layout Identification', \
                    message=message, parent=self.root)

                if yesnocancel:
                    self.logger.swapBlockBoundaries(page_id, ocrd_image_blocks)#save block recognition
                    self.logger.logPageImage(page_id, self.logic.wi.tiff.clone())#reference thumbnail
                    self.page_images[page_id][1] = True
                elif yesnocancel == None:
                    return
                
            # column
            column_id = [x for x in self.table_info if x[1] == column][0][0]
            self.logger.logWordBoundaries(page_id, self.iterating_word.box, \
                row, column_id)

       #update Word status to extracted
        last_selected = self.iterating_word.last_selected #grab before updated and wiped
        self.iterating_word.extracted = True #update, wipe all other priorities

        #deselect last selected in GUI if current inserted, alters GUI text and blocks
        if last_selected:
            self.logic.builders['image'].swapLastWordSelected()

        # insert data into table
        self.table.insertData(text, row=row, col=column)
        # iterate to the next available word
        self.iterateMethod(self.iterator.incrementWord)   

    # gui creation ----------------------------------------------------------------

    def frameWidgets(self) -> None:
        #each frame fills whole width
        self.frame.grid_columnconfigure(0, weight=1, pad=0)
        self.frame.grid_rowconfigure(0, weight=25, pad=0)
        self.frame.grid_rowconfigure(1, weight=75, pad=0)
        self.frame.grid_propagate(False)

        #table header frame: includes table data, extraction options, iterating options
        # -------------------------------------------------------------------
        self.header_height = int(self.height*25/100)-8
        header_frame = tk.Frame(self.frame, height=self.header_height)
        header_frame.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)
        header_frame.grid_columnconfigure(0, weight=1, pad=0)
        #weight rows for all headers above table
        w1, w2, w3 = 35, 35, 30
        header_frame.grid_rowconfigure(0, weight=w1, pad=0)
        header_frame.grid_rowconfigure(1, weight=w2, pad=0)
        header_frame.grid_rowconfigure(2, weight=w3, pad=0)
        header_frame.grid_propagate(False)

        # table name, extraction logging ---------------------------------
        # -------------------------------------------------------------------
        extract_options_frame = tk.Frame(header_frame, \
            height=int(self.header_height*w1/100)-4)
        extract_options_frame.pack_propagate(False)
        extract_options_frame.grid(row=0, column=0, sticky='nsew')
        #header ---------
        eoh = tk.Frame(extract_options_frame) #extraction options header
        eoh.pack(side=tk.TOP, fill=tk.X)
        #table name
        eoh1 = tk.Frame(eoh, width=self.width*.3, height=20)
        eoh1.pack_propagate(False)
        ttk.Label(eoh1, text='Table').pack(expand=True)
        eoh1.pack(side=tk.LEFT)
        #extraction logging
        eoh2 = tk.Frame(eoh, width=self.width*.7, height=20)
        eoh2.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        eoh2.grid_columnconfigure(0, weight=70, pad=0, uniform='column')
        eoh2.grid_columnconfigure(1, weight=30, pad=0, uniform='column')
        eoh2.grid_propagate(False)
        ttk.Label(eoh2, text='Extraction Logging', anchor=tk.CENTER).grid(row=0, column=0, sticky='ew')
        self.overwriting = tk.Label(eoh2, text='OVERWRITING', font=self.fonts.FONT10, fg='black')
        self.overwriting.grid(row=0, column=1, sticky='w')

        # eoh2.pack_propagate(False)
        # ttk.Label(eoh2, text='Extraction Logging').pack(expand=True)
        eoh2.pack(side=tk.LEFT)
        #separators
        eoh_sep = tk.Frame(extract_options_frame)
        ttk.Separator(eoh_sep).pack(fill=tk.X, padx=10)
        eoh_sep.pack(side=tk.TOP, fill=tk.X)
        # values ---------------
        #table lable, extraction dropdown, page dropdown, log checkbutton
        eov = tk.Frame(extract_options_frame) #extraction options values
        eov.pack(side=tk.TOP, fill=tk.X)
        # eov.pack_propagate(False)
        #table name
        eov1 = tk.Frame(eov, width=self.width*.3, height=30)
        eov1.pack_propagate(False)
        self.table_displayed = tk.StringVar() #table now
        ttk.Label(eov1, textvariable=self.table_displayed).pack(expand=True, pady=(5,0))
        eov1.pack(side=tk.LEFT)
        # extraction, page and logging ---------
        eov2 = tk.Frame(eov, width=self.width*.7, height=30)
        eov2.grid_propagate(False)
        eov2.grid_columnconfigure(0, weight=45, pad=0)
        eov2.grid_columnconfigure(1, weight=35, pad=0)
        eov2.grid_columnconfigure(2, weight=20, pad=0)
        eov2.pack(side=tk.LEFT, pady=(5,0))
        #extraction
        self.eov2_1 = tk.Frame(eov2, width=self.width*.7*.45, height=30)
        self.eov2_1.pack_propagate(False)
        self.extraction = tk.StringVar() #track selection
        choices = ['Select Extraction',]
        self.extraction_menu = ttk.OptionMenu(self.eov2_1, self.extraction, choices[0], *choices, \
            command=self._updatePageMenu)
        self.extraction_menu.pack(fill=tk.X, expand=True)
        self.eov2_1.grid(row=0, column=0, sticky='ew', padx=(25,5))
        #page
        self.eov2_2 = tk.Frame(eov2, width=self.width*.7*.35, height=30)
        self.eov2_2.pack_propagate(False)
        self.page = tk.StringVar()
        choices = ['Select Page',]
        self.page_menu = ttk.OptionMenu(self.eov2_2, self.page, choices[0], *choices, \
            command=self._verifyLogging)
        self.page_menu.pack(fill=tk.X, expand=True)
        self.eov2_2.grid(row=0, column=1, sticky='ew', padx=5)
        #logging
        eov2_3 = tk.Frame(eov2, width=self.width*.7*.20, height=30)
        eov2_3.pack_propagate(False)
        self.is_logging = tk.BooleanVar()
        ttk.Checkbutton(eov2_3, text='Logging?', variable=self.is_logging, \
            command=partial(self._verifyLogging, None)) \
            .pack(fill=tk.X, expand=True)
        eov2_3.grid(row=0, column=2, sticky='ew', padx=(10,0))

        # iterating options, last selected options ----------------------
        # -------------------------------------------------------------------
        h2 = int(self.header_height*w2/100)-4
        iterate_frame = tk.Frame(header_frame, height=h2)
        iterate_frame.grid(row=1, column=0, sticky='nsew', pady=5)
        iterate_frame.pack_propagate(False)
        # iteration ---------------
        # frame setup
        io_width = self.width*.3
        io = tk.Frame(iterate_frame, width=io_width) #iterate options
        for i in range(4):
            io.grid_columnconfigure(i, weight=25, pad=0)
        io.grid_rowconfigure(0, weight=50, pad=0)
        io.grid_rowconfigure(1, weight=50, pad=0)
        io.grid_propagate(False)
        #create buttons
        io_width_in = io_width / 4
        d = {'begin': (0, 0, self.iterator.getStartingPoint), 'loop': (0, 1, self.iterator.restartBlock), \
            '<<': (0, 2, self.iterator.decrementBlock), '>>': (0, 3, self.iterator.incrementBlock), \
            '<': (1, 0, self.iterator.decrementWord), '>': (1, 1, self.iterator.incrementWord)}
        for k, v in d.items():
            b_f = tk.Frame(io, width=io_width_in, height=30)
            b_f.grid(row=v[0], column=v[1])
            b_f.pack_propagate(False)
            ttk.Button(b_f, text=k, \
                command=partial(self.iterateMethod, v[2])).pack()
        io.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        #last selected -------------
        last_selected_width = self.width*.7
        ls = tk.Frame(iterate_frame, width=last_selected_width) #last selected frame
        ls.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ls.pack_propagate(False)
        
        #header
        lsh = tk.Frame(ls) #last selected header frame
        lsh.pack(side=tk.TOP, fill=tk.X)
        #last selected
        lsh_1 = tk.Frame(lsh, width=last_selected_width*.5, height=20)
        lsh_1.pack_propagate(False)
        ttk.Label(lsh_1, text='Last Selected').pack(expand=True)
        lsh_1.pack(side=tk.LEFT)
        #auto last selected as iterating
        lsh_2 = tk.Frame(lsh, width=last_selected_width*.5, height=20)
        lsh_2.pack_propagate(False)
        ttk.Label(lsh_2, text='Iterate Last').pack(expand=True)
        lsh_2.pack(side=tk.LEFT)
        #separator
        ls_sep = tk.Frame(ls)
        ttk.Separator(ls_sep).pack(fill=tk.X, padx=30)
        ls_sep.pack(side=tk.TOP, fill=tk.X)

        # last selected widget values
        lsv = tk.Frame(ls) #last selected values frame
        lsv.pack(side=tk.TOP, fill=tk.X)
        # last selected
        self.last_text = tk.StringVar()
        self.last_text.set('')
        lsv1 = tk.Frame(lsv, width=last_selected_width*.5, height=20)
        lsv1.pack_propagate(False)
        ttk.Label(lsv1, textvariable=self.last_text).pack(expand=True)
        lsv1.pack(side=tk.LEFT)
        # iterate last
        self.auto_iterate_last = tk.BooleanVar()
        lsv2 = tk.Frame(lsv, width=last_selected_width*.5, height=25)
        lsv2.pack_propagate(False)
        ttk.Checkbutton(lsv2, variable=self.auto_iterate_last).pack(expand=True)
        lsv2.pack(side=tk.LEFT)

        # table insertion options --------------------------------------------
        # -------------------------------------------------------------------
        h3 = int(self.header_height*w3/100)-4
        insert_table_frame = tk.Frame(header_frame, height=h3)
        insert_table_frame.grid(row=2, column=0, sticky='nsew')
        insert_table_frame.pack_propagate(False)

        # insert data into table  ------------------
        # frame setup
        it_width = self.width*.2
        it = tk.Frame(insert_table_frame, width=it_width) #insert table frame
        it.grid_propagate(False)
        tk.Button(it, text='Extract', relief='raised', bg=GuiColors.AMBER, \
            borderwidth=1, highlightbackground='black', padx=0, pady=0, height=30, font=self.fonts.FONT14, \
            command=self.insertCellData)\
            .pack(fill=tk.X, pady=(15,0))
        it.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # # table insertion: iterating, row, column datatype  -------------
        table_info_width = self.width*.8
        ti = tk.Frame(insert_table_frame, width=table_info_width) # table info frame
        ti.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ti.pack_propagate(False)
        
        #header
        tih = tk.Frame(ti) #last selected header frame
        tih.pack(side=tk.TOP, fill=tk.X)
        #iterating
        tih_1 = tk.Frame(tih, width=table_info_width*.4, height=20)
        tih_1.pack_propagate(False)
        ttk.Label(tih_1, text='Iterating').pack(expand=True)
        tih_1.pack(side=tk.LEFT)
        # row
        tih_2 = tk.Frame(tih, width=table_info_width*.1, height=20)
        tih_2.pack_propagate(False)
        ttk.Label(tih_2, text='Row').pack(expand=True)
        tih_2.pack(side=tk.LEFT)
        #column
        tih_3 = tk.Frame(tih, width=table_info_width*.3, height=20)
        tih_3.pack_propagate(False)
        ttk.Label(tih_3, text='Column').pack(expand=True)
        tih_3.pack(side=tk.LEFT)
        #datatype
        tih_4 = tk.Frame(tih, width=table_info_width*.2, height=20)
        tih_4.pack_propagate(False)
        ttk.Label(tih_4, text='Datatype').pack(expand=True)
        tih_4.pack(side=tk.LEFT)
        #separator
        ti_sep = tk.Frame(ti)
        ttk.Separator(ti_sep).pack(fill=tk.X, padx=30)
        ti_sep.pack(side=tk.TOP, fill=tk.X)

        # table info values
        tiv = tk.Frame(ti) # table info frame
        tiv.pack(side=tk.TOP, fill=tk.X, pady=(4,0))
        #iterating
        self.iterating_text = tk.StringVar()
        self.iterating_text.set('')
        tiv_1 = tk.Frame(tiv, width=table_info_width*.4, height=30)
        tiv_1.pack_propagate(False)
        ttk.Label(tiv_1, textvariable=self.iterating_text, anchor=tk.N).pack(expand=True)
        tiv_1.pack(side=tk.LEFT)
        #row
        #string and not int so that '' can occur
        self.row = tk.StringVar() #row selected
        tiv_2 = tk.Frame(tiv, width=table_info_width*.1, height=30)
        tiv_2.pack_propagate(False)
        ttk.Label(tiv_2, textvariable=self.row, anchor=tk.N).pack(expand=True)
        tiv_2.pack(side=tk.LEFT)
        #column
        self.column = tk.StringVar() #column selected
        tiv_3 = tk.Frame(tiv, width=table_info_width*.3, height=30)
        tiv_3.pack_propagate(False)
        ttk.Label(tiv_3, textvariable=self.column, anchor=tk.N).pack(expand=True)
        tiv_3.pack(side=tk.LEFT)
        #datatype
        self.datatype = tk.StringVar() #column selected
        tiv_4 = tk.Frame(tiv, width=table_info_width*.2, height=30)
        tiv_4.pack_propagate(False)
        ttk.Label(tiv_4, textvariable=self.datatype, anchor=tk.N).pack(expand=True)
        tiv_4.pack(side=tk.LEFT)

        # table frame --------------------------------------------
        # --------------------------------------------------------
        h4 = int(self.height*75/100)-8
        frame_table = tk.Frame(self.frame, height=h4)
        frame_table.grid(row=1, column=0, sticky='nsew',pady=(0,4))
        #height table will fill relative to weight and minus padding
        table_height = h4 - 50 #frame height - column header
        table_width = self.width - 70 #padding and row header
        self.table = OptimusTable(frame_table, table_width, table_height, reporter=self)# showtable=True
        # # AbsFrameBuilder.update(self) #update width/height for table to fill
        self.table.show()