import tkinter as tk
from tkinter import ttk as ttk
from functools import partial

from scrollbar.py_table_scroller import PyTableScroller
from gui_customization import GuiColors

class ExtractionBindingTableScroller(PyTableScroller):
    ######################################################
    # extension of scroller table for enforcing binding extractions
    ######################################################

    UNK_COLOR = '#a9a9b0'

    def __init__(self, frame, width, height, columns, weightings, widgets, upload_thumbnails, methodPassed):
        '''
        Param:
            upload_thumbnails - (dict)
                key: upload id
                value: PIL ImageTk PhotoImage
        '''
        super().__init__(frame, width, height, columns, weightings, widgets)

        self.reportBindingMethod = methodPassed
        #key upload index, value row options
        self.rows = dict()

        self.thumb_width = None #set for uniform thumbnail width
        for index, thumbnail in upload_thumbnails.items():
            self.addRow(index, thumbnail) #super create row frame
        
    def _addRow(self, row_frame, *args, **kwargs):

        index, thumbnail = args[0], args[1]
        default = 'Select Page' #default page selection value
        # page drop down selection, menu drop down is in, frame for unpacking selected page thumbnail,
        # button for altering color based off state, state of row for match, ignoring match checkbutton
        options = {'page_selection_var':tk.StringVar(value=default), 'page_selection_menu':None, \
            'thumbnail_frame':None, 'thumbnail_button':None, 'match_state':None, 'ignore_var':tk.BooleanVar()}

        # display current uploads and indexes
        space_in_row = 5
        upload_frame = tk.Frame(row_frame, bg=self.row_color)
        upload_frame.grid(row=0, column=0, padx=1, sticky='nsew')
        # calculate width
        bd = 2
        if self.thumb_width is None:
            self.thumb_width = thumbnail.width() + (2*bd)
        #add button to frame  
        b = tk.Button(upload_frame, text=str(index), bd=bd, bg=ExtractionBindingTableScroller.UNK_COLOR, \
            width=self.thumb_width, compound=tk.TOP, image=thumbnail)
        b.bind('<Button-1>', lambda e: 'break') # dont allow button to be selected
        b.pack(anchor=tk.CENTER, pady=space_in_row)

        # bind page selection in drop down
        menu_frame = tk.Frame(row_frame, bg=self.row_color)
        menu_frame.grid(row=0, column=1, padx=1, sticky='nsew')
        menu_frame.grid_rowconfigure(0, weight=1, pad=0)
        menu_frame.grid_columnconfigure(0, weight=1, pad=0)
        menu_frame.grid_propagate(False)
        menu_frame2 = tk.Frame(menu_frame, bg=self.row_color, height=15)
        menu_frame2.grid(row=0, column=0, sticky='ew', pady=space_in_row)
        menubutton = ttk.Menubutton(menu_frame2, textvariable=options['page_selection_var'])
        menu = tk.Menu(menubutton, tearoff=False)
        menu.add_command(label=default) #add first option
        menu.entryconfig(default, command=partial(self._displayPage, index, None, default, None))
        menubutton.configure(menu=menu)
        menubutton.pack(fill=tk.X, padx=10)
        options['page_selection_menu'] = menu

        # dispaly page images that are associated
        ref_frame = tk.Frame(row_frame, bg=self.row_color)
        ref_frame.grid(row=0, column=2, padx=1, sticky='nsew')
        ref_frame.grid_rowconfigure(0, weight=1, pad=0)
        ref_frame.grid_columnconfigure(0, weight=1, pad=0)
        f_inner = tk.Frame(ref_frame, width=self.thumb_width+6, bg=self.row_color)
        f_inner.pack_propagate(False)
        f_inner.pack(pady=5, expand=True, fill=tk.Y)
        options['thumbnail_frame'] = f_inner

        # verify upload to page match
        ver_frame = tk.Frame(row_frame, bg=self.row_color)
        ver_frame.grid(row=0, column=3, padx=1, sticky='nsew')
        ver_frame.grid_rowconfigure(0, weight=1, pad=0)
        ver_frame.grid_columnconfigure(0, weight=1, pad=0)
        ver_frame2 = tk.Frame(ver_frame, bg=self.row_color, height=10)
        ver_frame2.grid(row=0, column=0, sticky='ew', pady=space_in_row)
        ttk.Button(ver_frame2, text='Verify', \
            command=partial(self.reportBindingMethod, index, options['page_selection_var'])).pack()

        # ignore layout match
        ign_frame = tk.Frame(row_frame, bg=self.row_color)
        ign_frame.grid(row=0, column=4, padx=1, sticky='nsew')
        tk.Checkbutton(ign_frame, text='',  variable=options['ignore_var'], bg=self.row_color).pack(expand=True, fill=tk.Y)
        
        self.rows[index] = options

    def updateRows(self, logged_pages, page_thumbnails):
        ''' add rows to the scroll area for supplied options
        Param:
            logged_pages - (dict)
                key: page id
                value: LoggedPage object
            page_thumbnails - (dict)
                key: page id of png
                value: PIL ImageTk PhotoImage
        '''

        # for index, menu in self.upload_menus.items():
        for index, options in self.rows.items():
            menu = options['page_selection_menu']
            
            self._clearPageThumbnail(index) #delete button if exists
            self.rows[index]['ignore_var'].set(False) #reset ignore for upload

            #remove commands start after 'Select Page' to end
            menu.delete(0, menu.index('end'))
            default = 'Select Page'
            menu.add_command(label=default) #add first option
            menu.entryconfig(default, command=partial(self._displayPage, index, None, default, None))
            self.rows[index]['page_selection_var'].set('Select Page')

            # add all new page options
            for p_id, logged_page in logged_pages.items():
                name = logged_page.name
                try: #attempt read thumbnail for page id
                    page_thumbnail = page_thumbnails[p_id]
                except KeyError:
                    page_thumbnail = None

                menu.add_command(label=name)
                if len(logged_page.words) == 0:
                    menu.entryconfig(name, foreground='red', command=None)
                else:
                    menu.entryconfig(name, command=partial(self._displayPage, index, p_id, name, page_thumbnail))

    def _clearPageThumbnail(self, upload_index):
        ''' clear thumbnail inside of row index
        references frame to delete the inner widget
        Param:
            upload_index - (int) of row to access
        '''
        frame = self.rows[upload_index]['thumbnail_frame']
        # delete frames button
        for widget in frame.winfo_children():
            widget.destroy()
        self._refresh()

    
    def _displayPage(self, upload_index, page_id, page_name, thumbnail):
        ''' display the selected page for user to view
        Param:
            upload_index - (int) of row
            page_id - (int) of page id in extraction
            page_name - (str)
            thumbnail - (PIL.ImageTk.PhotoImage) adjusted to proper size
        '''
        
        string_var = self.rows[upload_index]['page_selection_var']
        # dont update same selection
        if string_var.get() == page_name:
            return
        # display selection
        string_var.set(page_name)
        # clear previous thumbnail at row index
        self._clearPageThumbnail(upload_index)
      
        # add new thumbnail if available   
        if page_name != 'Select Page' and thumbnail is not None:
            #add button to frame  
            # b = tk.Button(self.rows[upload_index]['thumbnail_frame'], bd=2, bg=ExtractionBindingTableScroller.UNK_COLOR, \
            #     compound=tk.TOP, width=self.thumb_width+6, image=thumbnail)
            b = tk.Button(self.rows[upload_index]['thumbnail_frame'], bd=2, \
                compound=tk.TOP, width=self.thumb_width+6, image=thumbnail)
            b.bind('<Button-1>', lambda e: 'break') # dont allow button to be selected
            b.pack(expand=True, anchor=tk.CENTER, fill=tk.Y)
            self.rows[upload_index]['thumbnail_button'] = b
            self.updateUploadMatchingState(upload_index) #update state
    
    def updateUploadMatchingState(self, upload_index, match=None, updating_gui=True):
        ''' update state (color) of upload and its binding if they are a match
        Args:
            upload_index - (int)
        Kwargs:
            match - (bool) if match or not at index
            updating_gui - (bool)
                flexibility to call this method to only update state
        '''
        if updating_gui:
            if match is None:
                self.rows[upload_index]['thumbnail_button']\
                    .configure(bg=ExtractionBindingTableScroller.UNK_COLOR)
            elif match is True:
                self.rows[upload_index]['thumbnail_button'].configure(bg=GuiColors.GREEN)
            elif match is False:
                self.rows[upload_index]['thumbnail_button'].configure(bg=GuiColors.LIGHT_RED)

        # set to None, True, or False
        self.rows[upload_index]['match_state'] = match

    def getPageSelectionAtRow(self, upload_id):
        ''' get page name selection at row
        Param:
            upload_id - (int)
        Returns:
            (str) can be default "Select Page"
        '''
        return self.rows[upload_id]['page_selection_var'].get()



            