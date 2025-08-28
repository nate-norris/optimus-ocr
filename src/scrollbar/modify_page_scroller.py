import tkinter as tk
from tkinter import ttk as ttk
from functools import partial

from scrollbar.py_scroller import PyScroller

class ModifyPageScroller(PyScroller):
    ######################################################
    # PyScroller implementation for modifying extraction pages
    # pages can be cleared of boundary boxes or deleted
    ######################################################

    def __init__(self, root, frame, width=None):
        self.width = width
        super().__init__(frame, width=self.width)
        # self.text = list()
        self.last_right_clicked = None
        
        self.delete_popup = tk.Menu(root, tearoff=0)
        self.delete_popup.add_command(label='Delete', \
            command=self.deleteWidget) #bind delete label

        self.pages = dict()

    def _addWidget(self, *args, **kwargs):

        unique_name = args[0]
        # gaurd adding
        if unique_name in self.pages.keys():
            return

        row_frame = tk.Frame(self.frame, bg='black', bd=1)
        # name
        internal_frame1 = tk.Frame(row_frame, width=self.width*.7) #set width width=self.width*.9
        internal_label = ttk.Label(internal_frame1, text=unique_name, anchor=tk.W)
        internal_label.pack(fill=tk.BOTH, expand=True, padx=(10,0))
        # internal_frame1.grid(row=0, column=0, sticky='nsew')
        internal_frame1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        # clear
        internal_frame2 = tk.Frame(row_frame, width=self.width*.3) #set width
        clear = tk.BooleanVar()
        ttk.Checkbutton(internal_frame2, text='Clear', variable=clear) \
            .pack(padx=(0,10), side=tk.RIGHT, anchor=tk.CENTER)
        # internal_frame2.grid(row=0, column=1, sticky='nsew')
        internal_frame2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        #pack row, save frame reference, return button
        row_frame.pack(side=tk.TOP, expand=True, fill=tk.X, \
            padx=5, pady=4, ipady=10)
        internal_label.bind(sequence='<Button-3>', func=self._revealPopup) #delete page popup
        internal_frame2.bind(sequence='<Button-3>', func=partial(self._revealPopup, page=unique_name))
        self.pages[unique_name] = (row_frame, clear) # reference

        return self.pages[unique_name] #storage for row and clearing

    def deleteWidget(self, *args):
        ''' implement to delete stored widget '''
        val_delete = self.last_right_clicked
        self.last_right_clicked = None
        self.pages[val_delete][0].pack_forget()
        del self.pages[val_delete]

        self._refresh()

    def getPages(self):
        ''' get unique pages in scrollbar
        Returns: (list) of page names
        '''
        return list(self.pages.keys())

    def getCleared(self):
        ''' get all cleared pages. scroller will not know if the page is new and does
        not actually need to be cleared
        Return - (list) of page names
        '''
        cleared_pages = list()
        #add all pages that are set to clear
        for name, v in self.pages.items():
            if v[1].get():
                cleared_pages.append(name)

        return cleared_pages 

    def _revealPopup(self, event, page=None):
        ''' reveals delete popup over the selected widget
        Param: 
            event- Object creating event
            page - optional kwarg for passing (str) of page name
        '''
        if page:
            self.last_right_clicked = page
        else:
            # save id of button right clicked
            self.last_right_clicked = event.widget.cget('text')

        # reveal the popup
        popup = self.delete_popup
        popup.post(event.x_root, event.y_root)