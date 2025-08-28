import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox
from functools import partial
from collections import OrderedDict

from gui_customization import GuiColors, GuiFonts
from scrollbar.enforce_dt_table import EnforceDatatypeTableScroller
from scrollbar.select_extraction_table import ExtractionSelectionTableScroller
from scrollbar.extraction_binding_table import ExtractionBindingTableScroller

class SetupExtractionModal(object):
    ######################################################
    # select options for running a specific extraction
    # users select one extraction method from provided table
    # one or more uploads can be bound to a page
    # datatypes have options to not be enforced
    ######################################################

    def __init__(self, root, logic, table_id, table_name, table_description, \
        all_extractions, logged_extractions, block_logger) -> None:
        '''
        Param:
            root - tk root origin
            logic - implement for db access and returning to caller
            table_id - (int)
            table_name - (str)
            table_description - (str)
            all_extractions, logged_extractions - 
                (dict) used to determine which extractions have logged words in a page
                key: extraction id
                value: LoggedExtraction
                    each LoggedExtraction contains LoggedPages containing LoggedBlocks/LoggedWords
            block_logger - (extraction_logging.block_data_logger.BlockDataLogger)
        '''

        self.top = tk.Toplevel(root)
        self.top.grab_set()
        self.top.title('Setup For Data Extraction')
        self.width, self.height = 1200, 700
        geo = str(self.width)+'x'+str(self.height)+'+0+30'
        self.top.geometry(geo)
        self.top.resizable(False, False)
        self.frame = ttk.Frame(self.top)
        self.frame.pack(expand=True, fill=tk.BOTH, side=tk.TOP)

        self.logic = logic #logic reference
        self.fonts = GuiFonts(root) #customize fonts
        self.table_id = table_id #current table selected
        self.working_images = self.logic.images.working_images #upload working images
        self.selected_extraction = None #current extraction id (int)
        #all extractions with at least one page that has been logged
        self.extractions = logged_extractions 
        self.block_logger = block_logger #logger for image comparison

        self.addWidgets(table_name, table_description, all_extractions)

    def _extractionSelected(self, extraction_id):
        ''' populate page options for a given extraction for binding in bind upload table
        Param:
            extraction_id - (int)
        '''
        #only populate table if different extraction id
        if self.selected_extraction == extraction_id:
            return
        self.selected_extraction = extraction_id

        logged_extraction = self.extractions[self.selected_extraction]
        #all pages in extraction
        pages_in_extraction = logged_extraction.pages

        # page images associated if any
        page_images = dict()
        thumb_width = self.logic.builders['upload_files'].scroller.canvas.winfo_width()
        for page_id, _ in pages_in_extraction.items(): 
            image = self.block_logger.getPageImage(page_id, thumb_width)
            if image:
                page_images[page_id] = image

        self.bind_scroller.updateRows(pages_in_extraction, page_images)

    def _verifyUploadBindings(self, upload_id, page_name_var, update_gui=True):
        ''' verify whether or not an uploads selected will be a layout match
        Param:
            upload_id - (int) associates to upload index
            page_name_var - (tk.StringVar) of selected page at upload index
        Kwargs:
            update_gui - (bool) option to not update gui if False
                default update gui
        '''
        #get page id based off extraction id and page name
        page_name = page_name_var.get()
        if page_name != 'Select Page':
            page_id = self._getPageID(page_name)
        else:
            return #no selection to verify
        
        # get blocks for upload
        working_image = self.working_images[upload_id]
        if not working_image.block_data: #data has been set
            self.logic.ocrWorkingImage(working_image.index)
        blocks = working_image.block_data.data

        #determine matching and update scroller
        is_match = self.block_logger.isPageMatchingBlocks(page_id, blocks)
        self.bind_scroller.updateUploadMatchingState(upload_id, match=is_match, \
            updating_gui=update_gui)
        return is_match

    def _verifyAllUploadBidings(self):
        ''' verify that all uploads are a match to their selected page 
        display a message of the results, scrollbar will be updated internally
        '''
        def addToMessage(list_to_add):
            message_add = ''
            for upload_id in list_to_add:
                message_add += str(upload_id)
                if upload_id != list_to_add[-1]:
                    message_add += ', '
            return message_add

        #iterate each upload
        ignored, passed, failed = list(), list(), list()
        for upload_id, _ in self.working_images.items():
            # tk StringVar at scroller row
            string_var = self.bind_scroller.rows[upload_id]['page_selection_var']
            #determine ignored, passed or failed
            if string_var.get() != 'Select Page':
                verified = self._verifyUploadBindings(upload_id, string_var)
            else:
                ignored.append(upload_id)
                continue #no selection has been made
            if verified:
                passed.append(upload_id)
            else:
                failed.append(upload_id)

        # display results of bindings
        message = 'The following results were determined after comparing the layouts of the uploads to the layout of the '
        message += 'previously logged file. A failed match may create an issue when mining data.'
        message += '\n\nPassed Uploads ---------------\n'
        message += addToMessage(passed)
        message += '\nFailed Uploads ----------------\n'
        message += addToMessage(failed)
        message += '\nNo Selection -------------------\n'
        message += addToMessage(ignored)
        tkMessageBox.showinfo(title='Verify Layouts', message=message, parent=self.top)

    def _runExtractions(self):
        ''' submit user options for auto running extraction '''
        #key upload id, value page id
        iterating_uploads = OrderedDict()
        for upload_id, _ in self.working_images.items():
            options = self.bind_scroller.rows[upload_id]
            # name or Select Page
            page_name = options['page_selection_var'].get()
            if page_name != 'Select Page':
        
                # perform ocr and update state of matching
                is_matching = options['match_state']
                if is_matching is None:
                    self._verifyUploadBindings(upload_id, options['page_selection_var'], update_gui=False)
                    is_matching = options['match_state'] #updated state True or False

                # add to what will be iterated
                if not is_matching and not options['ignore_var'].get():
                    continue
                else:
                    # add even if not matching blocks
                    iterating_uploads[upload_id] = self._getPageID(page_name)

        if len(iterating_uploads) == 0:
            message = 'Please make a selection for an upload. Additionally verify the layouts are '
            message += 'similiar or ignore the layout for the upload.'
            tkMessageBox.showwarning(title='Run Extraction', message=message, parent=self.top)
            return
        else:
            # column datatype enforced or not
            enforced_columns = dict()
            for column_id, bool_var in self.datatype_scroller.enforced.items():
                enforced_columns[column_id] = bool_var.get()

            self.top.grab_release()
            self.close()
            self.logic.autoRunExtractionMethod(self.selected_extraction, self.extractions[self.selected_extraction], \
                iterating_uploads, enforced_columns)

    def _getPageID(self, page_name):
        ''' helper method to determine page id at currently selected extraction
        Param:
            page_name - (string) 
                will be unique name within given extraction
        Returns:
            (int) of page id
        '''
        logged_extraction = self.extractions[self.selected_extraction]
        for p_id, logged_page in logged_extraction.pages.items():
            if logged_page.name == page_name:
                return p_id

    def addWidgets(self, table_name, table_description, all_extractions):

        #rows
        rw0, rw1, rw2, rw3 = .1, .3, .59, .06 #row weights
        self.frame.grid_rowconfigure(0, weight=int(rw0*100), pad=0, uniform='row')
        self.frame.grid_rowconfigure(1, weight=int(rw1*100), pad=0, uniform='row')
        self.frame.grid_rowconfigure(2, weight=int(rw2*100), pad=0, uniform='row')
        self.frame.grid_rowconfigure(3, weight=int(rw3*100), pad=0, uniform='row')
        #columns
        cw0, cw1 = .45, .55
        self.frame.grid_columnconfigure(0, weight=int(cw0*100), pad=0, uniform='column')
        self.frame.grid_columnconfigure(1, weight=int(cw1*100), pad=0, uniform='column')

        # table name and description
        table_title_frame = tk.Frame(self.frame)
        table_title_frame.grid(row=0, column=0, sticky='nsew', pady=(10,0), padx=30)
        tk.Label(table_title_frame, text=table_name, font=self.fonts.FONT12B).pack(side=tk.LEFT, padx=10)
        width = int(self.width * cw0 * .6) - 40 #column weights and padding
        tk.Label(table_title_frame, text=table_description, font=self.fonts.FONT10B, wraplength=width)\
            .pack(expand=True, fill=tk.BOTH, anchor=tk.CENTER, padx=20)

        #instructions
        inst_frame = tk.Frame(self.frame, bg='red')
        inst_frame.grid(row=0, column=1, sticky='nsew', pady=(10,0), padx=30)
        width = int(self.width * cw1) - 60 #column and padding width
        instructions = 'Select an extraction to extract data from uploads in the same order as previously logged pages. '
        instructions += 'Extractions and pages not containing any logged data will display as red. '
        instructions += 'Verifying Layouts checks upload to logged pages similiarities. '
        instructions += 'Unmatched bindings will be bypassed unless the layout is ignored.'
        tk.Label(inst_frame, text=instructions, fg='red', wraplength=width, justify=tk.LEFT)\
            .pack(expand=True, fill=tk.BOTH, anchor=tk.CENTER)

        # select an extraction
        ext_frame = tk.Frame(self.frame)
        pad_table = 10
        w = int(self.width * cw0) - (pad_table*2)
        h = int(self.height * rw1) - (pad_table*2)
        ext_frame.grid(row=1, column=0, sticky='nsew', padx=pad_table, pady=pad_table)
        columns = ['Extraction', 'Description', '']
        weightings = [.35, .5, .15]
        widgets = [tk.Label, tk.Label, tk.Button]
        self.extraction_scroller = ExtractionSelectionTableScroller(ext_frame, w, h, columns, weightings, \
            widgets, self._extractionSelected)
        for e_id, e in all_extractions.items():
            is_logged = e_id in self.extractions.keys()
            self.extraction_scroller.addRow(e_id, e.name, e.description, is_logged)
        self.extraction_scroller.pack()

        #enforce datatypes
        dt_frame = tk.Frame(self.frame)
        w = int(self.width * cw1) - (pad_table*2)
        h = int(self.height * rw1) - (pad_table*2)
        dt_frame.grid(row=1, column=1, sticky='nsew', padx=pad_table, pady=pad_table)
        columns = ['Column', 'Datatype', 'Description', 'Enforce']
        weightings = [.25, .25, .4, .1]
        widgets = [tk.Label, tk.Label, tk.Label, tk.Checkbutton]
        alt = [None, 'None', 'N/A', None]
        self.datatype_scroller = EnforceDatatypeTableScroller(dt_frame, w, h, columns, weightings, \
            widgets, alt)
        
        # (tuple of lists) containing column_id, column_name, datatype_id
        column_data = self.logic.db.getColumnDataByTableID(self.table_id)
        for c in column_data:
            if c[2]:
                dt_name, dt_description, _ = self.logic.db.getDatatypeInfo(c[2])
            else:
                dt_name, dt_description = None, None
            self.datatype_scroller.addRow(c[0], c[1], dt_name, dt_description)
        self.datatype_scroller.pack()

        # bind uploads to extraction pages
        bind_frame = tk.Frame(self.frame)
        pad_table_x = 80
        pad_table_y = 20
        w = int(self.width * (cw0+cw1)) - (pad_table_x*2)
        h = int(self.height * rw2) - (pad_table_y*2)
        bind_frame.grid(row=2, column=0, columnspan=2, sticky='nsew', padx=pad_table_x, pady=pad_table_y)
        columns = ['Upload', 'Page Name', 'Page Image', 'Verify Layout', 'Ignore Layout']
        weightings = [.2, .2, .2, .2, .2]
        widgets = [tk.Button, tk.Menubutton, tk.Button, tk.Button, tk.Checkbutton]
        # uploads for binding
        upload_thumbnails = dict() #key upload id, value, thumbnail
        for index, wi in self.logic.images.working_images.items():
            upload_thumbnails[index] = wi.thumbnail
        self.bind_scroller =  ExtractionBindingTableScroller(bind_frame, w, h, columns, weightings, \
            widgets, upload_thumbnails, self._verifyUploadBindings)
        self.bind_scroller.pack()

        # verify and run uploads
        run_frame = tk.Frame(self.frame)
        run_frame.grid(row=3, column=1, sticky='nsew', padx=(pad_table, pad_table_x))
        tk.Button(run_frame, text='Run Extraction', relief='raised', bg=GuiColors.AMBER, \
            borderwidth=1, highlightbackground='black', padx=0, pady=0, font=self.fonts.FONT14, \
            command=self._runExtractions)\
            .pack(side=tk.RIGHT, anchor='n')
        ttk.Button(run_frame, text='Verify All Layouts', command=self._verifyAllUploadBidings)\
            .pack(side=tk.RIGHT, anchor='n', padx=(0,20))

    def close(self):
        ''' close the modal '''
        self.top.destroy()