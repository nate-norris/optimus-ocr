
import tkinter as tk
import pandas as pd
import numpy as np

from pandastable_norris import Table, Menu #TableModel

#Overriden row and column classes
from table.optimus_column_header import OptimusColumnHeader
from table.optimus_row_header import OptimusRowHeader
class OptimusTable(Table):
    ######################################################
    # Implementation of pandastable for OCR Extraction
    # overrides various events and sends data back to an external caller "reporter"
    # contains custom Column objects with associated regular expressions
    ######################################################

    def __init__(self, frame, width, height, dataframe=None, reporter=None):
        ''' OVERRIDE initialize super table
        save access to external reporter
        Param:
            frame - tkinter frame which table will reside
            width - (int) table width
            height - (int) table height
            dataframe - pandas Dataframe to populate table
            reporter - (object) external caller to notify
        '''
        #frame setup
        frame.grid_rowconfigure(0, weight=10, pad=0)
        frame.grid_rowconfigure(1, weight=60, pad=0)
        frame.grid_rowconfigure(2, weight=30, pad=0)
        frame.grid_propagate(False)

        self.reporter = reporter #external called
        #data to None
        self.blankTableData()

        if dataframe is None: #set empty dataframe if none
            dataframe = pd.DataFrame()

        #super constructor
        Table.__init__(self, parent=frame, width=width, height=height, \
            dataframe=dataframe, rows=0, cols=0)

    def resetTable(self, t_id, name, description, data):
        ''' reset table to hold a new table 
        Param:
            t_id - (int) unique table ID
            name - (str) unique table name
            description - (str) description associated to table
            data - (tuple) of (lists) containing each table columns data
                [column_id, column_name, datatype_id, regular expressions (list)]
        '''
        #table data
        self.table_id = t_id
        self.table_name = name
        self.table_description = description

        #store column data
        # self.columns = list() #reset column list
        self.columns = dict()
        for col_data in data:
            c_id, c_n, d_id, regs, d_n = col_data
            self.columns[c_n] = self.Column(c_id, c_n, d_id, regs)
            # self.columns.append(self.Column(c_id, c_n, d_id, regs))
            self.addColumn(newname=c_n)

        self.setSelectedRow(0)#set row to 1
        self.adjustColumnWidths(limit=999)
        self.optimusRedraw()

    def blankTableData(self):
        self.table_id = None
        self.table_name = None
        self.table_description = None
        self.columns = dict()

    def show(self, callback=None):
        ''' OVERRIDE initial showing of table
        standard ColumnHeader and RowHeader are overridden for events
        '''
        self.tablecolheader = OptimusColumnHeader(self.parentframe, self, bg=self.colheadercolor)
        self.rowheader = OptimusRowHeader(self.parentframe, self)
        Table.show(self, callback=callback)
    
    def optimusRedraw(self):
        ''' redraw the table '''
        Table.update_rowcolors(self)
        Table.redraw(self)
        Table.tableChanged(self)
    
    def insertData(self, string, row=None, col=None):
        ''' insert provided string into a table cell by iloc index only
        Param:
            string - all data is passed as string
            row - (int) the row index
            col - (string) the column name
        '''
   
        def insertCellData(string, row, col):
            ''' insert provided string into a table cell by iloc index only
            Param:
                string - all data is passed as string
                row - the row index
                col - the column index
            '''
            # insert data
            self.model.df.iloc[row, col] = string
            Table.redraw(self)

        # table dictate selected row if none provided
        if row is None:
            row_index = Table.getSelectedRow(self) 
            if row_index is None:
                return #no row selected
        else:
            #offset row index from user view
            row_index = row - 1 

        # table dictates selected column if none provided
        if col is None:
            col_index = Table.getSelectedColumn(self)
            if col_index is None:
                return #no column selected
        else:
            col_index = self.model.df.columns.get_loc(col)

        #insert data at correct indexes
        insertCellData(string, row_index, col_index)

        # add a row if at the end of the table rows
        if row > len(self.model.df.index) - 1:
            self.addLowerRow(row)

        #next row selection
        self.setSelectedRow(row_index + 1)

    def addLowerRow(self, row_index):
        self.model.addRow(row_index)
        Table.update_rowcolors(self)
        Table.redraw(self)
        Table.tableChanged(self)

    #mouse keyboard event methods ---------------------------------------------------------------
    def handle_left_click(self, event):
        ''' OVERRIDE table cell clicked '''
        Table.handle_left_click(self, event)

    def handle_left_release(self,event):
        ''' OVERRIDE NOT IMPLEMENTED '''
        pass

    def handle_arrow_keys(self, event):
        ''' OVERRIDE NOT IMPLEMENTED '''
        pass
    
    def handle_double_click(self, event):
        ''' OVERRIDE cell selection '''
        if not self.model.df.empty:
            Table.handle_double_click(self, event)

    def handle_right_click(self, event):
        ''' OVERRIDE table cell right clicked '''
        # if not self.df.empty:
        if not self.model.df.empty:
            Table.handle_right_click(self, event)

    # table column methods -----------------------------------------------------------------------
    def setSelectedColumn(self, col_name):

        index = self.model.df.columns.get_loc(col_name)
        # Table.setSelectedCol(index)
        # Table.drawRect(Table.currentcol)
        # Table.drawSelectedCol()

        self.setSelectedCol(index)
        # self.drawRect(self.currentcol)
        self.drawSelectedCol(col=index)
        
        # colclicked = self.table.get_col_clicked(event)
        # self.table.setSelectedCol(colclicked)
        # self.table.drawSelectedCol()
        # self.drawRect(self.table.currentcol)


    # def TableColumnHeaderhandle_left_click(self,event):
    #     """Does cell selection when left mouse button is clicked"""

    #     self.delete('rect')
    #     self.table.delete('entry')
    #     self.table.delete('multicellrect')
    #     colclicked = self.table.get_col_clicked(event)
    #     if colclicked == None:
    #         return
    #     #set all rows for plotting if no multi selection
    #     if len(self.table.multiplerowlist) <= 1:
    #         self.table.allrows = True

    #     self.table.setSelectedCol(colclicked)
    #     if self.atdivider == 1:
    #         return
    #     self.drawRect(self.table.currentcol)
    #     #also draw a copy of the rect to be dragged
    #     self.draggedcol = None
    #     self.drawRect(self.table.currentcol, tag='dragrect',
    #                     color='lightblue', outline='white')
    #     if hasattr(self, 'rightmenu') and self.rightmenu != None:
    #         self.rightmenu.destroy()
    #     #finally, draw the selected col on the table
    #     self.table.drawSelectedCol()
    #     self.table.drawMultipleCells()
    #     self.table.drawMultipleRows(self.table.multiplerowlist)
    #     return

    #  def TABLEupdateColumn(self, colclicked): #probably not needed
    #     ''' update the column selected by notifying reporter
    #     callers:
    #         ColumnHeader calls this method to notify table during selection changes
    #         self calls whenever deleting a column
    #     '''
    #     try:
    #         #column name at index
    #         name = self.model.df.iloc[ : , colclicked].name
    #     except IndexError:
    #         #the column has been deleted
    #         name = '' #no name at index
    #     self.reporter.updateColumn(name)

    # def OptimsuColumnHeaderhandle_left_click(self, event):
    #     ''' left click column header implements updating last row count 
    #     reports selection back to table
    #     '''
    #     colclicked = self.table.get_col_clicked(event)
    #     if colclicked is None:
    #         return
    #     #call super column handling
    #     ColumnHeader.handle_left_click(self, event)
    #     self.table.updateColumn(colclicked) #notify table of column selection



    def addColumn(self, newname=None, dtype=np.object):
        ''' OVERRIDE add column to table method 
        Param: newname - string name to be added
                dtype - for optimus table will always be numpy object
        '''
        #add the column
        Table.addColumn(self, newname=newname, dtype=dtype)
        
        #add initial rows if just starting
        if len(self.model.df.columns) == 1:
            nan_list = list()
            for _ in range(0, 30):
                nan_list.append(np.nan)
            s = pd.Series(nan_list, dtype=dtype)
            self.model.df[newname] = self.model.df[newname].append(s, ignore_index=True)
            self.reporter.updateRow(1) #set first row in reporter
        
        self.optimusRedraw() #update the table view

    def updateColumn(self, colclicked):
        ''' update the column selected by notifying reporter
        callers:
            ColumnHeader calls this method to notify table during selection changes
            self calls whenever deleting a column
        '''
        try:
            #column name at index
            name = self.model.df.iloc[ : , colclicked].name
        except IndexError:
            #the column has been deleted
            name = '' #no name at index
        self.reporter.updateColumn(name)

    def deleteColumn(self):
        ''' OVERRIDE - delete a column
        modified to not select any columns after deletion
        '''
        n =  tk.messagebox.askyesno("Delete",
                                   "Delete Column?",
                                   parent=self.parentframe)
        if not n:
            return
        self.storeCurrent()
        cols = self.multiplecollist
        self.model.deleteColumns(cols)

        #redraw the table
        self.optimusRedraw()
        #notify reporter of column deletion
        self.updateColumn(cols[0])

        return

    def adjustColumnWidths(self, limit=30):
        """OVERRIDE
            Optimally adjust col widths to accomodate the longest entry \
            in each column - usually only called on first redraw.
        Args:
            limit: max number of columns to resize
        """

        if self.cols > limit:
            return
        self.cols = self.model.getColumnCount()
        for col in range(self.cols):
            colname = self.model.getColumnName(col)
            width = len(colname) * 10 + 20
            if width < 80:
                width = 80
            self.columnwidths[colname] = width
        return

    def getColumnRegexes(self, column_name):
        ''' get regular expressions associated to a table column
        Param:
            column_name - (str) will be unique for current table
        Returns:
            (list) of regular expressions
        '''
        return self.columns[column_name].regexes
    
    # table row methods --------------------------------------------------------
    def setSelectedRow(self, row):
        ''' OVERRIDE notify reporter of row change
        '''
        Table.setSelectedRow(self, row)
        Table.drawSelectedRow(self)
        gui_row = row + 1
        self.reporter.updateRow(gui_row)

    # table cell methods -------------------------------------------------------
    def popupMenu(self, event, rows=None, cols=None, outside=None):
        '''OVERRIDE - Custom right click menu
        only implements clear cells'''

        popupmenu = Menu(self, tearoff = 0)
        def popupFocusOut(event):
            popupmenu.unpost()
        
        # add commands here
        popupmenu.add_command(label='Clear', command= lambda: self.deleteCells(rows, cols))
        popupmenu.bind("<FocusOut>", popupFocusOut)
        popupmenu.focus_set()
        popupmenu.post(event.x_root, event.y_root)
        return popupmenu 

    class Column(object):
        ######################################################
        # basic column object for holding data 
        #       aside from OptimusTable column header and dataframes
        ######################################################

        def __init__(self, column_id, column_name, datatype_id, regs):
            '''
            Param:
                column_id - (int)
                column_name - (string)
                datatype_id - (int)
                regexes - (list) of individual word regular expressions
            '''
            self.column_id = column_id
            self.column_name = column_name
            self.datatype_id = datatype_id
            self.regexes = regs