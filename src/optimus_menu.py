import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox
from functools import partial

from gui_customization import GuiColors
from modals.boolean_modal import DataTypeBooleanModal
from modals.number_modal import DataTypeNumberModal
from modals.dereference_datatypes_modal import DereferenceDatatypesModal
from modals.new_table_modal import NewTableModal
from modals.new_extraction_modal import NewExtractionModal
from modals.modify_extraction_modal import ModifyExtractionModal
from modals.setup_extraction_modal import SetupExtractionModal

class OptimusMenu(object):
    ######################################################
    # Tkinter Menu for application
    ######################################################

    def __init__(self, root, logic):
        ''' initialize custom menu for application
        Param:
            root - tk.Tk() root
            logic - reporter for external method calls
        '''
        self.root = root
        self.logic = logic

        #image indexes in individual selection for OCR
        self.ocr_mult = list()
        self.table_mult = self.logic.db.getTableNames() #list of table names
        
        #view selections
        self.view_options = dict()
        options = ['last', 'column', 'selected', 'deselected', 'extracted', 'block']
        option_colors = [GuiColors.BLUE, GuiColors.DARK_BLUE, GuiColors.BLUE, \
            GuiColors.RED, GuiColors.BLACK, GuiColors.BLACK]
        for index, option in enumerate(options):
            assign = (tk.BooleanVar(), option_colors[index])
            self.view_options[option] = assign
            self.view_options[option][0].set(True) #turn on by default

        # tool word area selector
        self.word_selector = tk.BooleanVar()
        self.word_selector.set(False) #default off

        #call to create menu
        self.menu = self._createMenuBar() 
        self.root.config(menu=self.menu)

    # OCR methods ------------------------------------------------------------
    def addOCRSelection(self, index):
        ''' update multiple ocr selection dict
        Param:
            index - (int) corresponding to an image index
        '''
        self.ocr_mult.append(index) #store internal reference
        self.ocr_menu_mult.add_command(label=str(index), command=partial(self._ocrIndividual, index))
        self.root.update_idletasks()

    def deleteOCRSelection(self, value_delete):
        ''' delete a single menu selection based off image id
        Param:
            index_delete - the image id to be removed
        '''
        if len(self.ocr_mult) == 0:
            return #no items to delete

        # get index of deletion
        for i, v in enumerate(self.ocr_mult):
            if value_delete == v:
                index_delete = i
                break
        #remove from internal list by value
        self.ocr_mult.remove(value_delete) 
        #remove from menu widget by index
        self.ocr_menu_mult.delete(index_delete)

    def _ocrCurrent(self):
        self.logic.ocrCurrentWorkingImage()

    def _ocrAll(self):
        #notify it will take awhile and then continue
        image_items = len(self.ocr_mult)
        if image_items == 0:
            return #no items to ocr

        yesno = tkMessageBox.askquestion(title='OCR all images', message='This may take awhile.. Proceed?')
        if yesno == 'yes':
            for index in self.ocr_mult:
                self._ocrIndividual(index)

    def _ocrIndividual(self, index):
        self.logic.ocrWorkingImage(index)
        #pass index as could be for current working image
        self.logic.builders['image'].createRectangles(index=index)

    #DATA methods --------------------------------------------------------------------
    def addTableSelection(self, table_name):
        ''' update table options for delete and import
        Param:
            table_name - (string) unique table name
        '''
        #store in list
        self.table_mult.append(table_name)
        #delete table
        self.delete_table_menu.add_command(label=table_name, \
            command=partial(self._deleteTable, table_name))
        #import table
        self.import_table_menu.add_command(label=table_name, \
            command=partial(self._importTable, table_name))
        # modify extractions
        self.updateModifyExtractions()

        #update menu options
        self.root.update_idletasks()

    def _newDataTypeModal(self, d_type):
        ''' display and create a new datatype
        Param: 
            dtype - (string) of user datatype selection
        '''
        
        if d_type == 'Boolean':
            DataTypeBooleanModal(self.root, self.logic)
        elif d_type == 'Number':
            DataTypeNumberModal(self.root, self.logic)
        elif d_type == 'Text':
            pass #TODO finalize modals and bind to database correctly
        
    def _dereferenceDataTypeModal(self):
        #display modal to remove datatypes
        DereferenceDatatypesModal(self.root, self.logic)

    def _newTableModal(self):
        #display modal for a new table creation
        NewTableModal(self.root, self.logic)

    def _deleteTable(self, name):
        ''' delete a table and all associated data
        Param:
            name - (str) unique table name
        '''
        message = 'This will delete all data and saved extractions associated to'
        message += ' table: ' + name + '\n'
        message += 'Proceed with deletion?'
        yes_no = tkMessageBox.askyesno(title='Delete Table', message=message, parent=self.root)

        if yes_no: #selected yes

            #remove from menu items
            self.table_mult.remove(name) #remove from storage
            self.delete_table_menu.delete(name) #remove menus
            self.import_table_menu.delete(name)
            self.updateModifyExtractions()

            #remove from database, table, columns, extractions
            self.logic.db.deleteTable(name)

            #clear gui table if needed]
            if self.logic.builders['ocr_main'].table.table_name == name:
                self.logic.builders['ocr_main'].clearTable()

    def _importTable(self, name):
        self.logic.builders['ocr_main'].initializeTable(name)
    
    def _exportTable(self):
        '''export the current table to a csv where the user specifies
        Returns if no table has been selected
        '''
        table = self.logic.builders['ocr_main'].table
        if table.table_name != None:
            table.doExport(filename=None) #allow user specify file

    #extraction methods --------------------------------------------------------------------
    def _newExtractionModal(self):
        NewExtractionModal(self.root, self.logic)

    def _modifyExtractionModal(self, extraction_name):
        ''' pull up modal to modify an existing extraction
        Param: extraction_name - (str) unique name
        '''
        #data will exists
        data = self.logic.db.getExtractionTopData()[extraction_name]
        ModifyExtractionModal(self.root, self.logic, extraction_name, data[0], \
            data[2], data[3])

    def updateModifyExtractions(self):
        ''' update menu to display most recent tables, extractions and pages
        data for extractions will be modified in database
        data for table will be stored in self.table_mult
        '''

        try:
            self.extraction_menu.delete('Modify')
        except tk.TclError:
            pass #first load no Modify yet

        data = self.logic.db.getExtractionTopData()

        #modify extraction
        modify_extraction_menu = tk.Menu(self.extraction_menu, tearoff=False) #add tables to this
        modify_extraction_menu.add_command(label='Tables', state=tk.DISABLED) # modify headers
        modify_extraction_menu.add_separator()
        #tables and associated extractions
        for t_name in self.table_mult:
            #extraction menu for table
            extractions_for_table = tk.Menu(modify_extraction_menu, tearoff=False)
            #iterate current extraction data and make menu
            if data:
                for e_name, vals in data.items(): 
                    if vals[0] == t_name: #add all commands for table
                        extractions_for_table.add_command(label=e_name, \
                            command=partial(self._modifyExtractionModal, e_name))
            # create table menu and store reference
            modify_extraction_menu.add_cascade(label=t_name, menu=extractions_for_table)
            # self.table_extraction_menu_items[t_name] = {'table_extractions':extractions_for_table}
        self.extraction_menu.add_cascade(label='Modify', menu=modify_extraction_menu) #add to extraction menu

    def _runExtraction(self):

        from extraction_logging.logged import LoggedTable
        from extraction_logging.block_data_logger import BlockDataLogger

        # setup data and check for missing data
        table = self.logic.builders['ocr_main'].table
        block_logger = BlockDataLogger(db=self.logic.db)
        if table.table_id: #table is set
            table_provided = True
            logged_table = LoggedTable(table.table_id, self.logic.db)
            logged_extractions = logged_table.getExtractionsWithLoggedWords()
        else:
            table_provided = False

        #display any errors or create modal
        if not table_provided:
            tkMessageBox.showwarning(title="No Table Provided", \
                message='Please select a table before proceeding.', parent=self.root)
        elif table_provided and len(logged_extractions) == 0:
            message = 'There are currently no extraction methods for this table'
            message += ' that have any previously logged word locations.\n'
            message += 'Please ensure that desired data is logged when inserting data into this table.'
            tkMessageBox.showwarning(title='Missing Logged Extractions', \
                message=message, parent=self.root)
        elif self.logic.builders['upload_files'].scroller.isEmpty():
            message = 'Please upload a file to begin running an extraction method.'
            tkMessageBox.showwarning(title='No Uploads', message=message, parent=self.root)
        else:
            SetupExtractionModal(self.root, self.logic, table.table_id, table.table_name, \
                table.table_description, logged_table.extractions, logged_extractions, block_logger)

    #view boundary box methods --------------------------------------------------------------------

    def updateRectanglePriority(self):
        ''' notify Block/Word iterator and image builder of a change in priorities for the user
        '''
        block = self.view_options['block'][0].get()
        #leave out iterating
        last = self.view_options['last'][0].get()
        column = self.view_options['column'][0].get()
        selected = self.view_options['selected'][0].get()
        deselected = self.view_options['deselected'][0].get()
        extracted = self.view_options['extracted'][0].get()

        #update iterator priorities
        self.logic.builders['ocr_main'].iterator.updatePriorities(last, column, \
            selected, deselected)
        
        self.logic.builders['image'].updatePriorities(block=block, last_selected=last, \
            column_match=column, selected=selected, deselected=deselected, extracted=extracted)

    #TOOL methods --------------------------------------------------------------------
    def wordSelectorOn(self):
        ''' notify external caller to update extraction selector value 
        must keep as separate method as builders will not have been added
        '''
        is_on = self.word_selector.get()
        updated = self.logic.builders['image'].setOcrSelector(is_on)
        if not updated:
            self.word_selector.set(False)

    # MENU BAR creation ------------------------------------------------------------
    def _createMenuBar(self):
        ''' create and return menu bar for the application 
        Returns: tk.Menu
        '''
        # the main menu
        menu = tk.Menu(self.root, tearoff=False)

        # ocr selection pulldown menu
        ocr_menu = tk.Menu(self.root, tearoff=False)
        ocr_menu.add_command(label='Current', command=self._ocrCurrent) #current ocr
        ocr_menu.add_command(label='All', command=self._ocrAll) #all images ocr
        #individual images ocr
        self.ocr_menu_mult = tk.Menu(ocr_menu, tearoff=False)
        for index in self.ocr_mult:
            self.ocr_menu_mult.add_command(label=str(index), command=partial(self._ocrIndividual, index))
        ocr_menu.add_cascade(label='Individual', menu=self.ocr_menu_mult)
        #add options to menu
        menu.add_cascade(label='OCR', menu=ocr_menu)

        # data and table pulldown menu ---------------------------------------------------------
        data_menu = tk.Menu(self.root, tearoff=False)
        #datatypes creation
        datatypes_menu = tk.Menu(data_menu, tearoff=False)
        datatypes_menu.add_command(label='Boolean', command=partial(self._newDataTypeModal, 'Boolean'))
        datatypes_menu.add_command(label='Number', command=partial(self._newDataTypeModal, 'Number'))
        datatypes_menu.add_command(label='Text', command=partial(self._newDataTypeModal, 'Text'))
        data_menu.add_cascade(label='New Datatype', menu=datatypes_menu)
        # delete datatypes
        data_menu.add_command(label='Dereference Datatype(s)', command=self._dereferenceDataTypeModal)
        data_menu.add_separator()
        # add a new table
        data_menu.add_command(label='New Table', command=self._newTableModal)
        # delete a table and all associated data / import a table
        self.delete_table_menu = tk.Menu(data_menu, tearoff=False)
        self.import_table_menu = tk.Menu(data_menu, tearoff=False)
        for t_name in self.table_mult:
            self.delete_table_menu.add_command(label=t_name, \
                command=partial(self._deleteTable, t_name))
            self.import_table_menu.add_command(label=t_name, \
                command=partial(self._importTable, t_name))
        data_menu.add_cascade(label='Delete Table', menu=self.delete_table_menu)
        data_menu.add_cascade(label='Import Table', menu=self.import_table_menu)
        #export a table
        data_menu.add_command(label='Export Table', command=self._exportTable)
        #add pulldown to menu
        menu.add_cascade(label='Data', menu=data_menu)

        #extraction pulldown menu ---------------------------------------------------------
        self.extraction_menu = tk.Menu(self.root, tearoff=False)
        #new extraction
        self.extraction_menu.add_command(label='New', command=self._newExtractionModal)
        # run extraction
        self.extraction_menu.add_command(label='Run', command=self._runExtraction)
        #modify extraction
        self.updateModifyExtractions()
        # add pull down to menu
        menu.add_cascade(label='Extraction', menu=self.extraction_menu)

        # iterating and ocr boundary box in view ---------------------------------------------------------
        view_menu = tk.Menu(self.root, tearoff=False)
        for k, v in self.view_options.items():
            #add separator between word and block view
            if k == 'block':
                view_menu.add_separator()
            # checkbutton on by default
            view_menu.add_checkbutton(label=k, variable=v[0], onvalue=True, offvalue=False, foreground=v[1])
            view_menu.entryconfig(k, command=self.updateRectanglePriority)
        #add pulldown to menu
        menu.add_cascade(label='Iterate Priority', menu=view_menu)
 
        # tools ---------------------------------------------------------
        tool_menu = tk.Menu(self.root, tearoff=False)
        tool_menu.add_checkbutton(label='Word Selector', variable=self.word_selector, onvalue=True, offvalue=False)
        tool_menu.entryconfig('Word Selector', command=self.wordSelectorOn)
        #add pulldown to menu
        menu.add_cascade(label='Tools', menu=tool_menu)

        # return completed tk.Menu
        return menu