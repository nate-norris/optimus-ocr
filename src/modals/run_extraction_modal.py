import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox
from functools import partial
import pandas as pd

from gui_customization import GuiColors, GuiFonts
from scrollbar.select_extraction_table import ExtractionSelectionTableScroller
from scrollbar.extraction_binding_table import ExtractionBindingTableScroller

class RunExtractionModal(object):
    ######################################################
    # iterate through an extraction pages and pull data from similiar files
    # boundaries will appear where previously logged and detect text
    # datatypes of original column binding can be enforced
    ######################################################

    def __init__(self, root, view_options, last_wi_id, geo, logic, \
        logged_extraction, table, upload_to_page, enforced_columns):
        from copy import deepcopy
        ''' 
        Param:
            root - (tk.Tk)
            view_options - (dict) stored for resetting selections upon exit
                key: iterating priority key, value: (bool)
            last_wi_id - last working image id (upload) selected
                used for reselecting after completed
            geo - window geometry string
            logic - gui logic
            logged_extraction - (extraction_logging.logged.LoggedExtraction)
                contains boundary pixels for pages containing blocks and words
            table - (table.OptimusTable) currently selected table for data insertion
            upload_to_page - (collections.OrderedDict)
                key: upload id, value: page id
            enforced_columns - (dict)
                key: column id, value: bool
        '''
        def createMenuBar():
            menu = tk.Menu(self.top, tearoff=False)
            cd_menu = tk.Menu(self.top, tearoff=False) #column to datatype menu
            #key: column id, value: column name, datatype name, is enforced, regexes
            for col_id, column_data in self.columns.items():
                dt_name = column_data[1]
                if dt_name is None: #allow altering of enforcement
                    label = column_data[0]+': N/A'
                    cd_menu.add_command(label=label, foreground='red', command=None)
                else: #add option that cannot be selected
                    cd_menu.add_checkbutton(label=column_data[0]+': '+dt_name, \
                        variable=column_data[2], onvalue=True, offvalue=False, \
                        command=partial(self._updateDatatypeState, col_id))
            menu.add_cascade(label='Enforce Datatypes', menu=cd_menu)
            return menu # return completed tk.Menu

        # window setup
        self.top = tk.Toplevel(root)
        self.top.grab_set()
        self.top.title('Data Extraction: '+logged_extraction.name)
        self.top.geometry(geo)
        self.top.resizable(False, False)
        self.top.protocol("WM_DELETE_WINDOW", self.close)
        self.logic = logic
        fonts = GuiFonts(root)
        self.bold = fonts.FONT11B

        # .logged_extraction = logged_extraction # boundaries within extraction method
        self.table = table #OptimusTable

        # upload and iterating boundary indexes
        self.upload_to_page = upload_to_page # user uploads to page id binding
        self.upload_to_logged_page = dict()
        for upload_id, page_id in self.upload_to_page.items():
            self.upload_to_logged_page[upload_id] = deepcopy(logged_extraction.getLoggedPage(page_id))


        self.upload_selected = list(self.upload_to_page.keys())[0]
        self.iterating_indexes = dict() #key: upload id, value: logged word index
        for upload_id, _ in self.upload_to_page.items():
            self.iterating_indexes[upload_id] = 0 #default 0
        self.iterating_box = None #logged.LoggedWord at iterating index within upload
        self.extracting_word = None #block_data.Word within logged.LoggedWord boundary

        # store column data
        self.columns = dict() #key: column id, value: column name, datatype name, is enforced, regexes
        for info in self.logic.db.getTableDataByTableID(table.table_id):
            self.columns[info[0]] = [info[1], info[4], \
                tk.BooleanVar(value=enforced_columns[info[0]]), info[3]]

        # layout GUI
        self.addWidgets()
        self.menu = createMenuBar()
        self.top.config(menu=self.menu)

        # store previous selections and reset upon close
        self.view_options = view_options
        self.last_wi_id = last_wi_id

        # first upload is selected along with first word
        self._selectUpload() #upload_selected set

    def _iterateUpload(self, is_add=True):
        ''' go to next or previous upload in que
        current upload must be selected
        Param:
            is_add - (bool) 
                represents if going to next (True) or previous (False)
        '''
        current_upload_id = self.upload_selected
        # forward or reversed dictionary 
        upload_to_page = self.upload_to_page.items() if is_add \
            else reversed(self.upload_to_page.items())
 
        # go to next upload
        # if at beg(going back) or end(going forward) no upload will be selected
        break_next = False
        for upload_id, _ in upload_to_page:
            if break_next: #will only go to next if not at end
                self.upload_selected = upload_id
                self._selectUpload()
                break
            if upload_id == current_upload_id:
                break_next = True # go to next upload after this loop

    def _selectUpload(self):
        ''' simulate selecting an upload by id
        automatically select first available boundary box that has not been binded
        '''
        upload_id = self.upload_selected

        self._clearLastIterationWord() # clear last word data
        #get rid of iterating boundary
        self.logic.builders['image'].clearLastBoundary()

        self.logic.builders['upload_files'].thumbnailSelected(upload_id)
        self._nextIteratingBoundary(is_add=True, curr_as_last=False)

    def _nextIteratingBoundary(self, is_add=True, curr_as_last=True):
        ''' go to the next available logged word boundary within the upload
        Param:
            is_add - (bool)
                iterating forward (True), backward (False)
            curr_as_last - (bool)
                place the current iterating index for this upload to the last and check
                all previous boundary boxes (iteration will place last while resetting upload will
                select the previous index if available)
        '''
        def getLoggedBoundaryIndex(logged_words, current_index, is_add, curr_as_last):
            ''' starting at the current index that is iterating within a page
            find the first boundary that is not already bound
            Param:
                logged_words - (list) of logged.LoggedWords in an uploads page
                current_index - (int) current que index for LoggedWord in an uploads page
            '''
            if not is_add:
                s, e, it =  len(logged_words)-1, -1, -1
            else:
                s, e, it = 0, len(logged_words), 1
            
            # create order of next word item to select
            bef_indexes, aft_indexes = list(), list() #before and after index
            passed_curr = False
            # for i, _ in enumerate(logged_words):
            for i in range(s, e, it):
                # passing current index for word in page
                if i == current_index:
                    passed_curr = True
                    if curr_as_last:
                        continue #dont add current here but append to end
                # add in former or latter to current selected index
                aft_indexes.append(i) if passed_curr else bef_indexes.append(i)
            if curr_as_last and current_index is not None: #otherwise would be appended to aft_indexes
                bef_indexes.append(current_index)
            word_indexes_ordered = aft_indexes + bef_indexes

            # get first word that is not already bound
            for index in word_indexes_ordered:
                if not logged_words[index].is_bound:
                    return index
            return None #no available boundary detected

        if self.upload_selected is None:
            return
        
        logged_page_words = self.upload_to_logged_page[self.upload_selected].words
        # index if found, None if not
        index = getLoggedBoundaryIndex(logged_page_words, self.iterating_indexes[self.upload_selected], \
            is_add, curr_as_last)

        if index is None:
            self.iterating_indexes[self.upload_selected] = None
            self.iterating_box = None
            # clear supposed row and column
            self.row_orig.set('')
            self.column_orig.set('')

            self._clearLastIterationWord()
            self.overwriting.configure(fg='black')
            self._updateDatatypeState(None) #clear datatype
        else:
            self.iterating_indexes[self.upload_selected] = index
            self.iterating_box = logged_page_words[index]

            # display what row and column would be entered into
            self.row_orig.set(self.iterating_box.row)
            # set column name
            name = [v[0] for c_id, v in self.columns.items() if c_id == self.iterating_box.column][0]
            self.column_orig.set(name)

            # ensure enforced col/row is implemented
            self._enforceRow()
            self._enforceColumn()
            #update boundary values
            self._updateIteratingBoundary()

    def _findWordMatch(self, blocks, h):
        ''' find a matching word object based off outer boundary box
        Param:
            blocks - (dict WorkingImage.BlockData.data)
            h - (list) outer pixel boundaries
        Returns:
            (block_data.Word) on success (None) on failure
        '''
        for _, block_o in blocks.items():
            for _, word_o in block_o.words.items(): #all words in blocks
                x1, y1, x2, y2 = word_o.box
                if x1 >= h[0] and y1 >= h[1] and x2 <= h[2] and y2 <= h[3]:
                    return word_o # first match found
        return None #no matches

    def _updateIteratingBoundary(self):
        ''' update boundary on canvas and search for any new words within the boundary
        requires there to be an available iterating box to search within / update
        '''
        
        if not self.iterating_box: #requires a boundary box for detection
            return

        boundary = self.iterating_box.getBoundaries() #x1, y1, x2, y2
        ratio = self.logic.wi.ratio #canvas to actual image ratio
        # tol = self.tolerance.get() #user defined pixel tolerance
        tol_x = self.tolerance_x.get()
        tol_y = self.tolerance_y.get()
        lat = self.lateral.get() #lateral pixel offset
        vert = self.vertical.get() * -1 #vertical pixel offset
        column_bound = self.iterating_box.column #column that iterating box should be in

        # draw boundary on canvas for user to view about where words will be searched
        boundary_adjusted = [int(x*ratio) for x in boundary]
        # adjust for user tolerance by adding/removing pixels
        highs_adjusted = [boundary_adjusted[0]-tol_x+lat, boundary_adjusted[1]-tol_y+vert, \
            boundary_adjusted[2]+tol_x+lat, boundary_adjusted[3]+tol_y+vert]
        self.logic.builders['image'].drawExtractionBoundary(highs_adjusted)

        # verify if word found in boundary with tolerance and adjustments taken into account
        # actual_tol = int(tol / ratio) #larger pixels
        actual_tol_x = int(tol_x / ratio)
        actual_tol_y = int(tol_y / ratio)
        actual_lat = int(lat / ratio)
        actual_vert = int(vert / ratio)
        outer_boundary = [boundary[0]-actual_tol_x+actual_lat, boundary[1]-actual_tol_y+actual_vert, \
            boundary[2]+actual_tol_x+actual_lat, boundary[3]+actual_tol_y+actual_vert]
        #None or block_data.Word within boundary region
        word_o = self._findWordMatch(self.logic.wi.block_data.data, outer_boundary)

        if word_o is None: #no word found
            self._clearLastIterationWord()
            return
        elif self.extracting_word and word_o: #dont update items for the same identified object
            if self.extracting_word.word_id == word_o.word_id:
                return
   
        #overwrite previous extraction Word
        self.extracting_word = word_o #set as new word
        # update datatype match and text if present
        self._updateDatatypeState(column_bound) 
        #display actual boundary on canvas
        self.logic.builders['image'].drawExtractionWord(self.extracting_word.box2)
        #show text 
        self.extracting_word_text.set(self.extracting_word.text)

    def _updateDatatypeState(self, col_id):
        ''' update the state of datatype matches
        updates occur whenever a new boundary is selected (may or may not have a datatype) or
            when the user has modified a columns requirement for datatype enforcement
        Param:
            col_id (int) column id
        '''

        if self.iterating_box is None: # no datatype or found word to check
            self.enforced.set(False)
            self.datatype.configure(text='N/A', fg='black')
            self.extract_button.configure(state=tk.DISABLED)
            return
        elif col_id != self.iterating_box.column: #iterating box is set
            return # no need to update if not current iterating box
        
        dt_name = self.columns[col_id][1]
        if dt_name:
            self.datatype.configure(text=dt_name)
        else:
            self.datatype.configure(text='N/A')

        is_enf = self.columns[col_id][2].get()
        self.enforced.set(is_enf)
        if self.extracting_word is None: #no word found so no need to enforce and cant extract
            self.datatype.configure(fg='black')
            self.extract_button.configure(state=tk.DISABLED)
        elif self.extracting_word is not None and is_enf and dt_name:
            regexes = self.columns[col_id][3] #may or may not have regexes
            matched = self.logic.matchText(self.extracting_word.text, regexes)
            if matched:
                self.datatype.configure(fg='green')
                self.extract_button.configure(state=tk.NORMAL)
            else:
                self.datatype.configure(fg='red')
                self.extract_button.configure(state=tk.DISABLED)
        else:
            self.datatype.configure(fg='black')
            self.extract_button.configure(state=tk.NORMAL)

    def _updateDatatypeState2(self, col_id):
        ''' update the state of datatype matches
        requires there to be a boundary box with a word found inside as well as to be updating datatype
        associated to the column identified
        Param:
            col_id (int) column id
        '''
        # only update if there is a box that should have a match and a word found inside
        if self.iterating_box is None or self.extracting_word is None: #no box or word
            return
        elif col_id != self.iterating_box.column: #box column is not same
            return

        # match, no match or no need datatype
        # update if working on the bound column for boundary box
        is_enf = self.columns[col_id][2].get()
        self.enforced.set(is_enf)
        dt_name = self.columns[col_id][1]

        if dt_name and is_enf: # if there is a datatype and its enforce
            regexes = self.columns[col_id][3] #may or may not have regexes
            matched = self.logic.matchText(self.extracting_word.text, regexes)
            if matched:
                self.datatype.configure(fg='green')
                self.extract_button.configure(state=tk.NORMAL)
            else:
                self.datatype.configure(fg='red')
                self.extract_button.configure(state=tk.DISABLED)
        else: #not enforced datatype or could have no datatype
            self.datatype.configure(fg='black')
            self.extract_button.configure(state=tk.NORMAL)

    def _clearLastIterationWord(self):
        ''' get rid of storage/ display of a word identified in boundary region '''
        self.extracting_word = None
        self.logic.builders['image'].clearLastWord()
        self.extracting_word_text.set('')

    def _enforceRow(self):
        ''' enforce original iterating boudary row if required
        add rows if table does not have enough and update GUI
        '''
        # row - (int) gui row, not pandas dataframe row
        enforced_row = self.row_orig.get()
        if enforced_row == '' or not self.lock_row.get():
            return

        #length of rows from 0 to gui row - 1
        # equivalent to gui row max
        current_table_count = self.table.model.getRowCount()
        enforced_row = int(enforced_row)
        if enforced_row > current_table_count:
            # add rows to table
            while enforced_row > current_table_count:
                current_table_count += 1
                self.table.addLowerRow(current_table_count)
            #reset spinner
            self._updateRowSpinner(enforced_row)
        self._setRow(enforced_row) #select next row
    
    def _confirmRow(self):
        ''' confirm row selection and reset if row is locked
        add rows to table and update GUI when needed ()
        '''
        if self.lock_row.get():
            self.table_row.set(self.last_table_row.get()) #reset to last enforced
            #no need to update last_table_row, select table row or confirm overwriting
            return
        
        desired_row = self.table_row.get()
        if desired_row > self.table.model.getRowCount():
            self.table.addLowerRow(desired_row) #add row to table
            self._updateRowSpinner(desired_row) #add new max row to spinner
        
        self._setRow(desired_row)
    
    def _setRow(self, row):
        ''' update GUI widgets for confirmed selected row '''
        self.table_row.set(row)
        self.last_table_row.set(row)
        self.table.setSelectedRow(row-1) #update table GUI
        self._confirmOverwriting() #check data present

    def _updateRowSpinner(self, row):
        ''' set max row and update tkinter spinbox, max set to one more than current max
        Param:
            row = (int) new max row
        '''
        self.row_max = row + 1
        self.row_spinner.grid_forget()
        self.row_spinner = ttk.Spinbox(self.f2_0_1, from_=1, to=self.row_max, increment=1, \
            textvariable=self.table_row, command=self._confirmRow)
        self.row_spinner.grid(row=0, column=0)
        
    def _enforceColumn(self):
        ''' enforce original iterating boudary column if required
        update GUI
        '''

        enforced_column = self.column_orig.get() # column name
        if enforced_column == '' or not self.lock_column.get():
            return

        self.table_column.set(enforced_column)
        self.last_table_column.set(enforced_column)
        self.table.setSelectedColumn(enforced_column) #select column in GUI
        self._confirmOverwriting()

    def _confirmColumn(self):
        ''' confirm if the next setting column is allowed and update GUI '''

        if self.lock_column.get():
            self.table_column.set(self.last_table_column.get()) #reset to last enforced
            return

        desired_column = self.table_column.get()
        self.last_table_column.set(desired_column)
        self.table.setSelectedColumn(desired_column) #select column in GUI
        self._confirmOverwriting() # update overwriting

    def _confirmOverwriting(self):
        ''' check if overwriting cell data and update GUI if overwriting '''
        # data at row, column of pandas dataframe
        data = self.table.model.df.iloc[self.table.getSelectedRow(), \
            self.table.getSelectedColumn()]
        #set color
        color = 'black' if pd.isnull(data) else 'red'
        self.overwriting.configure(fg=color)

    def _extractMethod(self):
        ''' extract the text of block_data.Word found in logged.LoggedWord boundary
        setup next row and boundary to check
        '''
        if self.extracting_word is None:
            return
        #insert at selected row and column
        r = self.table_row.get()
        self.table.insertData(self.extracting_word_text.get(), \
            row=r, col=self.table_column.get())

        self._setRow(r + 1) #select the next as standard, will be overwritten if enforced
        self.iterating_box.is_bound = True #set to bound
        self.logic.builders['image'].clearLastBoundary() #unselect in case none next
        self._nextIteratingBoundary() #increment to next available logged word

    def _runExtractions(self):
        ''' submit user options for auto running extraction '''

        ratio = self.logic.wi.ratio #canvas to actual image ratio
        actual_tol_x = int(self.tolerance_x.get() / ratio)
        actual_tol_y = int(self.tolerance_y.get() / ratio)
        actual_lat = int(self.lateral.get() / ratio)
        actual_vert = int(self.vertical.get()*-1 / ratio)

        for _, logged_page in self.upload_to_logged_page.items():
            for logged_word in logged_page.words:
                if logged_word.is_bound:
                    continue #skip word if bound
                
                boundary = logged_word.getBoundaries()
                outer_boundary = [boundary[0]-actual_tol_x+actual_lat, boundary[1]-actual_tol_y+actual_vert, \
                    boundary[2]+actual_tol_x+actual_lat, boundary[3]+actual_tol_y+actual_vert]
                
                #None or block_data.Word within boundary region
                word_o = self._findWordMatch(self.logic.wi.block_data.data, outer_boundary)
                if word_o:
                    row = logged_word.row
                    col_id = logged_word.column
                    #key: column id, value: column name, datatype name, is enforced, regexes
                    data = self.columns[col_id]
                    col_name, dt_name, is_enf, regexes = \
                        data[0], data[1], data[2].get(), data[3]

                    # add rows to table if eeded
                    current_table_count = self.table.model.getRowCount()
                    while row > current_table_count:
                        current_table_count += 1
                        self.table.addLowerRow(current_table_count)
                    
                    if dt_name and is_enf: # if there is a datatype and its enforce   
                        if self.logic.matchText(word_o.text, regexes):
                            self.table.insertData(word_o.text, row=row, col=col_name)
                            logged_word.is_bound = True
                    else: #not enforced datatype
                        self.table.insertData(word_o.text, row=row, col=col_name)
                        logged_word.is_bound = True

        self._updateRowSpinner(self.table.model.getRowCount()) #update gui of max allowed row

    def close(self):
        ''' close the modal '''

        self.logic.builders['image'].clearLastBoundary()
        self.logic.builders['image'].clearLastWord() 
        #update all previous settings when finished
        for key, val in self.view_options.items():
            self.logic.optimus_menu.view_options[key][0].set(val)
        self.logic.optimus_menu.updateRectanglePriority()
        # reselect working image
        if self.last_wi_id: #reselect last working image
            self.logic.builders['upload_files'].thumbnailSelected(self.last_wi_id)

        self.top.destroy()


    def addWidgets(self):
        #outer frame setup
        self.frame = tk.Frame(self.top)
        self.frame.pack(expand=True, fill=tk.BOTH, side=tk.TOP, padx=10)
        self.frame.grid_columnconfigure(0, weight=1, pad=0)
        rw0, rw1, rw2 = .33, .33, .33 #row weights
        self.frame.grid_rowconfigure(0, weight=int(rw0*100), pad=0, uniform='row')
        self.frame.grid_rowconfigure(1, weight=int(rw1*100), pad=0, uniform='row')
        self.frame.grid_rowconfigure(2, weight=int(rw2*100), pad=0, uniform='row')
        self.frame.grid_propagate(False)
        pad_rows = 2

        # first row setup
        f1 = tk.Frame(self.frame)
        f1.grid(row=0, column=0, sticky='nsew', pady=pad_rows)
        f1.grid_rowconfigure(0, weight=1, pad=0)
        f1_cw0, f1_cw1, f1_cw2, f1_cw3 = .19, .31, .31, .19
        f1.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f1.grid_columnconfigure(0, weight=int(f1_cw0*100), pad=0, uniform='column')
        f1.grid_columnconfigure(1, weight=int(f1_cw1*100), pad=0, uniform='column')
        f1.grid_columnconfigure(2, weight=int(f1_cw2*100), pad=0, uniform='column')
        f1.grid_columnconfigure(3, weight=int(f1_cw3*100), pad=0, uniform='column')
        f1.grid_propagate(False)

        # next and previous boundary
        f1_0 = tk.Frame(f1)
        f1_0.grid(row=0, column=0, sticky='nsew', padx=2)
        ttk.Label(f1_0, text='BOUNDARY', anchor=tk.CENTER).pack(fill=tk.X)
        f1_0_0 = tk.Frame(f1_0)
        f1_0_0.pack(fill=tk.BOTH, expand=True)
        f1_0_0.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f1_0_0.grid_columnconfigure(0, weight=50, pad=0, uniform='column')
        f1_0_0.grid_columnconfigure(1, weight=50, pad=0, uniform='column')
        f1_0_0.grid_propagate(False)
        ttk.Button(f1_0_0, text='<', command=partial(self._nextIteratingBoundary, is_add=False))\
            .grid(row=0, column=0)
        ttk.Button(f1_0_0, text='>', command=self._nextIteratingBoundary).grid(row=0, column=1)

        # tolerance
        f1_1 = tk.Frame(f1)
        f1_1.grid(row=0, column=1, sticky='nsew', padx=2)
        f1_1.grid_rowconfigure(0, weight=30, pad=0, uniform='row')
        f1_1.grid_rowconfigure(1, weight=70, pad=0, uniform='row')
        f1_1.grid_columnconfigure(0, weight=40, pad=0, uniform='column')
        f1_1.grid_columnconfigure(1, weight=30, pad=0, uniform='column')
        f1_1.grid_columnconfigure(2, weight=30, pad=0, uniform='column')
        f1_1.grid_propagate(False)
        ttk.Label(f1_1, text='TOLERANCE:', anchor=tk.CENTER).grid(row=1, column=0)
        ttk.Label(f1_1, text='X', anchor=tk.CENTER).grid(row=0, column=1)
        ttk.Label(f1_1, text='Y', anchor=tk.CENTER).grid(row=0, column=2)
        self.tolerance_x = tk.IntVar(value=5)
        ttk.Spinbox(f1_1, from_=0, to=50, increment=1, width=10, textvariable=self.tolerance_x, \
            command=self._updateIteratingBoundary).grid(row=1, column=1, padx=3, pady=2)
        self.tolerance_y = tk.IntVar(value=5)
        ttk.Spinbox(f1_1, from_=0, to=50, increment=1, width=10, textvariable=self.tolerance_y, \
            command=self._updateIteratingBoundary).grid(row=1, column=2, padx=3, pady=2)

        # pixel offset
        f1_2 = tk.Frame(f1)
        f1_2.grid(row=0, column=2, sticky='nsew', padx=2)
        f1_2.grid_rowconfigure(0, weight=30, pad=0, uniform='row')
        f1_2.grid_rowconfigure(1, weight=70, pad=0, uniform='row')
        f1_2.grid_columnconfigure(0, weight=40, pad=0, uniform='column')
        f1_2.grid_columnconfigure(1, weight=30, pad=0, uniform='column')
        f1_2.grid_columnconfigure(2, weight=30, pad=0, uniform='column')
        f1_2.grid_propagate(False)
        ttk.Label(f1_2, text='OFFSET:', anchor=tk.CENTER).grid(row=1, column=0)
        ttk.Label(f1_2, text='X', anchor=tk.CENTER).grid(row=0, column=1)
        ttk.Label(f1_2, text='Y', anchor=tk.CENTER).grid(row=0, column=2)
        self.lateral = tk.IntVar(value=0)
        ttk.Spinbox(f1_2, from_=-30, to=30, increment=1, width=10, textvariable=self.lateral, \
            command=self._updateIteratingBoundary).grid(row=1, column=1, padx=3, pady=2)
        self.vertical = tk.IntVar(value=0)
        ttk.Spinbox(f1_2, from_=-30, to=30, increment=1, width=10, textvariable=self.vertical, \
            command=self._updateIteratingBoundary).grid(row=1, column=2, padx=3, pady=2)

        # next and previous upload
        f1_3 = tk.Frame(f1)
        f1_3.grid(row=0, column=3, sticky='nsew', padx=2)
        ttk.Label(f1_3, text='UPLOAD', anchor=tk.CENTER).pack(fill=tk.X)
        f1_3_0 = tk.Frame(f1_3)
        f1_3_0.pack(fill=tk.BOTH, expand=True)
        f1_3_0.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f1_3_0.grid_columnconfigure(0, weight=50, pad=0, uniform='column')
        f1_3_0.grid_columnconfigure(1, weight=50, pad=0, uniform='column')
        f1_3_0.grid_propagate(False)
        ttk.Button(f1_3_0, text='<<', command=partial(self._iterateUpload, is_add=False))\
            .grid(row=0, column=0)
        ttk.Button(f1_3_0, text='>>', command=self._iterateUpload)\
            .grid(row=0, column=1)

        # second row setup
        f2 = tk.Frame(self.frame)
        f2.grid(row=1, column=0, sticky='nsew', pady=pad_rows)
        f2_cw0, f2_cw1, f2_cw2 = .25, .4, .35
        f2.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f2.grid_columnconfigure(0, weight=int(f2_cw0*100), pad=0, uniform='column')
        f2.grid_columnconfigure(1, weight=int(f2_cw1*100), pad=0, uniform='column')
        f2.grid_columnconfigure(2, weight=int(f2_cw2*100), pad=0, uniform='column')
        f2.grid_propagate(False)

        #row, row actual, row spinner, lock row
        f2_0 = tk.Frame(f2)
        f2_0.grid(row=0, column=0, sticky='nsew', padx=2)
        f2_0.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
        f2_0.grid_rowconfigure(0, weight=30, pad=0, uniform='row')
        f2_0.grid_rowconfigure(1, weight=70, pad=0, uniform='row')
        f2_0.grid_propagate(False)
        f2_0_0 = tk.Frame(f2_0)
        f2_0_0.grid(row=0, column=0, sticky='nsew')
        f2_0_0.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f2_0_0.grid_columnconfigure(0, weight=50, pad=0, uniform='column')
        f2_0_0.grid_columnconfigure(1, weight=50, pad=0, uniform='column')
        ttk.Label(f2_0_0, text='ROW:', anchor=tk.W).grid(row=0, column=0, sticky='ew')
        self.row_orig = tk.StringVar(value='') #ints or empty
        ttk.Label(f2_0_0, textvariable=self.row_orig, font=self.bold).grid(row=0, column=1)
        self.f2_0_1 = tk.Frame(f2_0)
        self.f2_0_1.grid(row=1, column=0, sticky='nsew')
        self.f2_0_1.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        self.f2_0_1.grid_columnconfigure(0, weight=50, pad=0, uniform='column')
        self.f2_0_1.grid_columnconfigure(1, weight=50, pad=0, uniform='column')
        self.table_row = tk.IntVar(value=1)
        self.last_table_row = tk.IntVar(value=1)
        #updated row range, always allow one higher than row count
        self.row_max = self.table.model.getRowCount()+1
        self.row_spinner = ttk.Spinbox(self.f2_0_1, from_=1, to=self.row_max, increment=1, \
            textvariable=self.table_row, command=self._confirmRow)
        self.row_spinner.grid(row=0, column=0)
        self.lock_row = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.f2_0_1, text='lock', variable=self.lock_row, command=self._enforceRow)\
            .grid(row=0, column=1)

        # column, column actual, column spinner, lock column
        f2_1 = tk.Frame(f2)
        f2_1.grid(row=0, column=1, sticky='nsew', padx=2)
        f2_1.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
        f2_1.grid_rowconfigure(0, weight=35, pad=0, uniform='row')
        f2_1.grid_rowconfigure(1, weight=65, pad=0, uniform='row')
        f2_1.grid_propagate(False)
        f2_1_0 = tk.Frame(f2_1)
        f2_1_0.grid(row=0, column=0, sticky='nsew')
        ttk.Label(f2_1_0, text='COLUMN:', anchor=tk.W)\
            .pack(side=tk.LEFT)
        self.column_orig = tk.StringVar(value='')
        ttk.Label(f2_1_0, textvariable=self.column_orig, font=self.bold, anchor=tk.W)\
            .pack(side=tk.LEFT, padx=(15,0))
        f2_1_1 = tk.Frame(f2_1)
        f2_1_1.grid(row=1, column=0, sticky='nsew')
        f2_1_1.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f2_1_1.grid_columnconfigure(0, weight=75, pad=0, uniform='column')
        f2_1_1.grid_columnconfigure(1, weight=25, pad=0, uniform='column')
        self.table_column = tk.StringVar()
        self.last_table_column = tk.StringVar()
        vals = [v[0] for k, v in self.columns.items()] #all column names
        ttk.Spinbox(f2_1_1, values=vals, textvariable=self.table_column, \
            command=self._confirmColumn).grid(row=0, column=0, sticky='ew')
        self.lock_column = tk.BooleanVar(value=True)
        ttk.Checkbutton(f2_1_1, variable=self.lock_column, command=self._enforceColumn, text='lock')\
            .grid(row=0, column=1)

        # datatype and value
        f2_2 = tk.Frame(f2)
        f2_2.grid(row=0, column=2, sticky='nsew', padx=2)
        f2_2.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f2_2.grid_columnconfigure(0, weight=70, pad=0, uniform='column')
        f2_2.grid_columnconfigure(1, weight=30, pad=0, uniform='column')
        f2_2_0 = tk.Frame(f2_2)
        f2_2_0.grid(row=0, column=0, sticky='nsew', padx=2)
        f2_2_0.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
        f2_2_0.grid_rowconfigure(0, weight=30, pad=0, uniform='row')
        f2_2_0.grid_rowconfigure(1, weight=70, pad=0, uniform='row')
        ttk.Label(f2_2_0, text='DATATYPE:', anchor=tk.W).grid(row=0, column=0, sticky='ew')
        self.datatype = tk.Label(f2_2_0, text='N/A', anchor=tk.W, font=self.bold)
        self.datatype.grid(row=1, column=0, sticky='ew')
        #datatype enforced
        f2_2_1 = tk.Frame(f2_2)
        f2_2_1.grid(row=0, column=1, sticky='nsew', padx=2)
        f2_2_1.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
        f2_2_1.grid_rowconfigure(0, weight=30, pad=0, uniform='row')
        f2_2_1.grid_rowconfigure(1, weight=70, pad=0, uniform='row')
        ttk.Label(f2_2_1, text='enforced', anchor=tk.W).grid(row=0, column=0, sticky='ew')
        self.enforced = tk.BooleanVar(value=False)
        enf = ttk.Checkbutton(f2_2_1, text='', variable=self.enforced)
        enf.grid(row=1, column=0, sticky='w', padx=(15,0))
        enf.bind('<Button-1>', lambda e: 'break') # dont allow to be selected
        
        # third row setup
        f3 = tk.Frame(self.frame)
        f3.grid(row=2, column=0, sticky='nsew', pady=pad_rows)
        f3_cw0, f3_cw1, f3_cw2, f3_cw3 = .20, .35, .25, .2
        f3.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        f3.grid_columnconfigure(0, weight=int(f3_cw0*100), pad=0, uniform='column')
        f3.grid_columnconfigure(1, weight=int(f3_cw1*100), pad=0, uniform='column')
        f3.grid_columnconfigure(2, weight=int(f3_cw2*100), pad=0, uniform='column')
        f3.grid_columnconfigure(3, weight=int(f3_cw3*100), pad=0, uniform='column')
        f3.grid_propagate(False)

        #overwriting and extraction
        f3_0 = tk.Frame(f3)
        f3_0.grid(row=0, column=0, sticky='nsew', padx=2)
        f3_0.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
        f3_0.grid_rowconfigure(0, weight=30, pad=0, uniform='row')
        f3_0.grid_rowconfigure(1, weight=70, pad=0, uniform='row')
        self.overwriting = tk.Label(f3_0, text='OVERWRITING', anchor=tk.CENTER, \
            font=self.bold, fg='black')
        self.overwriting.grid(row=0, column=0, sticky='ew')
        self.extract_button = ttk.Button(f3_0, text='Extract', command=self._extractMethod)
        self.extract_button.grid(row=1, column=0, sticky='nsew', pady=3)

        # text detected
        f3_1 = tk.Frame(f3)
        f3_1.grid(row=0, column=1, sticky='nsew', padx=25)
        f3_1.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
        f3_1.grid_rowconfigure(0, weight=30, pad=0, uniform='row')
        f3_1.grid_rowconfigure(1, weight=70, pad=0, uniform='row')
        ttk.Label(f3_1, text='TEXT DETECTED', anchor=tk.W)\
            .grid(row=0, column=0, sticky='ew')
        self.extracting_word_text = tk.StringVar(value='') #LoggedWord.text
        ttk.Entry(f3_1, textvariable=self.extracting_word_text).grid(row=1, column=0, sticky='ew')

        # extract all
        f3_2 = tk.Frame(f3)
        f3_2.grid(row=0, column=2, sticky='nsew', padx=2)
        f3_3 = tk.Frame(f3)
        f3_3.grid(row=0, column=3, sticky='nsew', padx=5, pady=5)
        ttk.Button(f3_3, text='Extract All', command=self._runExtractions)\
            .pack(expand=True, fill=tk.BOTH)