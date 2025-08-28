import tkinter as tk
from tkinter import ttk as ttk
from functools import partial

from builders.builder_abstract import AbsFrameBuilder
from gui_customization import GuiColors
from scrollbar.thumbnail_button_scroller import ThumbnailButtonScroller

class UploadFilesViewBuilder(AbsFrameBuilder):
    ######################################################
    #
    # builder pattern scrollbar widget to upload and select files
    # displays thumbnails of uploads as buttons
    # can upload, delete uploads, and select uploads
    #
    ######################################################

    def frameSetup(self, root, screen_height, screen_width, row_weightings, col_weightings):
        self.row = 0
        self.col = 0
        self.row_span = 2
        self.col_span = 1

        self.root = root
        self.height, self.width = self._getFrameDimensions(screen_height, screen_width, \
            row_weightings, col_weightings, self.row, self.col, self.row_span, self.col_span)

    def addFrame(self, name):
        self.frame = super().frameCreator(self.root, name, self.row, \
            self.col, rs=self.row_span, cs=self.col_span)
        self.frame.pack_propagate(False) #stop widgets from resizing the frame
        
        #builder attributes
        self.last_right_clicked = None #id (int) of image object for deletion
        self.last_left_clicked = None #id (int) of image object for selection
        
    def frameWidgets(self):
        
        # self.upload_button = ttk.Button(self.frame, text='Upload Files')
        self.upload_button = tk.Button(self.frame, text='Upload Files', \
            bg=GuiColors.AMBER, relief='flat',bd=0, \
            borderwidth=0, padx=0, pady=0, font=self.fonts.FONT14)

        self.scroller = ThumbnailButtonScroller(self.frame)
        #reusable delete image popup
        self.delete_popup = tk.Menu(self.root, tearoff=0)
        
    def frameLayout(self):
        
        self.upload_button.pack(side=tk.BOTTOM, fill=tk.X)
        self.scroller.pack()
    
    def frameLogic(self, logic):
        self.logic = logic #keep reference
        self.upload_button.bind(sequence='<Button-1>', func=self.logic.uploadFiles) #upload images button

        self.delete_popup.add_command(label='Delete', command=self.logic.deleteUploadLogic) #bind delete label

    def insertImageThumbnail(self, index, thumbnail):
        ''' update thumbnail canvas with clickable thumbnail button and bind events 
        Param:
            index - (int) index of the new WorkingImage object
            thumbnail - PIL ImageTk.PhotoImage thumbnail
        '''
        button = self.scroller.add(index, thumbnail, GuiColors.GREY)
        button.configure(command=partial(self.thumbnailSelected, index)) #select image
        button.bind(sequence='<Button-3>', func=self._revealPopup) #delete image popup

    def _revealPopup(self, event):
        ''' reveals delete popup over the selected widget
        Param: event- Object creating event
        '''
        # save id of button right clicked
        self.last_right_clicked = int(event.widget.cget('text'))

        # reveal the popup
        popup = self.delete_popup
        popup.post(event.x_root, event.y_root)

    def deleteUpload(self) -> int: 

        id_image = self.last_right_clicked #get last clicked id
        self.last_right_clicked = None #reset clicked id

        #if deleting last image clicked reset it
        selected_deleted = False
        if self.last_left_clicked == id_image:
            self.last_left_clicked = None
            selected_deleted = True

        #unpack, delete widget and reset scrollarea
        self.scroller.deleteWidget(id_image)
        return (id_image, selected_deleted)

    def thumbnailSelected(self, upload_id):
        '''passes handling of event which will call ImageViewBuilder '''
        #rest last widget selected color
        if self.last_left_clicked:
            last_button = self.scroller.getWidget(self.last_left_clicked)
            last_button.configure(bg=GuiColors.GREY)

        self.last_left_clicked = upload_id
        #change thumbnail button color
        current_button = self.scroller.getWidget(self.last_left_clicked)
        current_button.configure(bg=GuiColors.AMBER)

        #notify logic that photo was selected
        self.logic.uploadSelected(self.last_left_clicked)