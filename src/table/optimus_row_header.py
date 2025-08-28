from pandastable_norris.headers import RowHeader
from pandastable_norris import Menu #TableModel

class OptimusRowHeader(RowHeader):
    ######################################################
    # custom implementation of pandastable RowHeader class
    # overrides various events and sends needed data back to table
    ######################################################

    def __init__(self, parent=None, table=None, width=50):
        RowHeader.__init__(self, parent=parent, table=table, width=width)

    def handle_left_click(self, event):
        """OVERRIDE, Handle left click"""
        if len(self.table.model.df.columns) == 0:
            return #no rows in table

        rowclicked = self.table.get_row_clicked(event)

        self.startrow = rowclicked
        if 0 <= rowclicked < self.table.rows:
            self.delete('rect')
            self.table.delete('entry')
            self.table.delete('multicellrect')
            #set row selected
            self.table.setSelectedRow(rowclicked) #NORRIS WORKING OVERRIDE
            self.table.drawSelectedRow()
            self.drawSelectedRows(self.table.currentrow)

        return

    def handle_left_ctrl_click(self, event):
        pass #no multiple selections
    def handle_left_shift_click(self, event):
        pass #no multiple selections
    def handle_right_click(self, event):
        if len(self.table.model.df.columns) == 0:
            return
        else:
            RowHeader.handle_right_click(self, event)

    def handle_mouse_drag(self, event):
        pass #no multiple selections

    def popupMenu(self, event, rows=None, cols=None, outside=None):
        """Add left and right click behaviour for canvas, should not have to override
            this function, it will take its values from defined dicts in constructor"""

        defaultactions = {"Add Row(s)" : lambda: self.table.addRows(),}
        main = ["Add Row(s)",]

        popupmenu = Menu(self, tearoff = 0)
        def popupFocusOut(event):
            popupmenu.unpost()
        for action in main:
            popupmenu.add_command(label=action, command=defaultactions[action])

        popupmenu.bind("<FocusOut>", popupFocusOut)
        popupmenu.focus_set()
        popupmenu.post(event.x_root, event.y_root)
        return popupmenu