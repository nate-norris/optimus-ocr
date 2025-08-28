from pandastable_norris.headers import ColumnHeader
from pandastable_norris import Menu #TableModel

class OptimusColumnHeader(ColumnHeader):
    ######################################################
    # custom implementation of pandastable ColumnHeader class
    # overrides various events and sends needed data back to table
    ######################################################
    def __init__(self, parent, table, bg='gray25'):
        # self, parent=None, table=None, bg='gray25'):
        ColumnHeader.__init__(self, parent=parent, table=table, bg=bg)

    def handle_right_click(self, event):
        """override parent only allow specific column deletions, respond to a right click"""
        pass #do not implement, use below for deleting column

        # if self.table.enable_menus == False:
        #     return
        # colclicked = self.table.get_col_clicked(event)
        # multicollist = self.table.multiplecollist
        # if len(multicollist) > 1:
        #     pass
        # else:
        #     self.handle_left_click(event)
        # if colclicked != None:
        #     #only show popup if a column is right clicked?
        #     self.rightmenu = self.popupMenu(event, colclicked)
        # return

    def handle_left_click(self, event):
        ''' left click column header implements updating last row count 
        reports selection back to table
        '''
        colclicked = self.table.get_col_clicked(event)
        if colclicked is None:
            return
        #call super column handling
        ColumnHeader.handle_left_click(self, event)
        self.table.updateColumn(colclicked) #notify table of column selection
    
    def handle_left_ctrl_click(self, event):
        pass #no muliple column selection
    def handle_left_shift_click(self, event):
        pass #no multiple column selection
    def handle_double_click(self, event):
        pass #dont sort column
    
    def popupMenu(self, event, colclicked):
        """Add left and right click behaviour for column header"""

        df = self.table.model.df
        if len(df.columns)==0:
            return

        multicols = self.table.multiplecollist
        colnames = list(df.columns[multicols])[:4]
        colnames = [str(i)[:20] for i in colnames]
        if len(colnames)>2:
            colnames = ','.join(colnames[:2])+'+%s others' %str(len(colnames)-2)
        else:
            colnames = ','.join(colnames)
        popupmenu = Menu(self, tearoff = 0)
        def popupFocusOut(event):
            popupmenu.unpost()

        popupmenu.add_command(label="Delete Column", command=self.table.deleteColumn)
        popupmenu.bind("<FocusOut>", popupFocusOut)
        popupmenu.focus_set()
        popupmenu.post(event.x_root, event.y_root)
        # applyStyle(popupmenu)
        return popupmenu