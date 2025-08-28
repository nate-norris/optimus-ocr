import tkinter as tk

from scrollbar.py_scroller import PyScroller

class ThumbnailButtonScroller(PyScroller):
    ######################################################
    # PyScroller implementation 
    # thumbnail widget buttons added to scrollbar
    # button binding done elsewhere
    ######################################################

    THUMB_OFFSET = 20 #offset size used in thumbnail creation

    def __init__(self, frame):
        super().__init__(frame)
        self.buttons = dict()#stores button objects

    def _addWidget(self, *args, **kwargs):
        #button parameters
        index, thumbnail, color = args[0], args[1], args[2]
        # calculate width
        bd = 2
        padding = 40
        width = thumbnail.width() + (2*ThumbnailButtonScroller.THUMB_OFFSET) \
            - (2*bd) - padding
        #add button to frame  
        b = tk.Button(self.frame, text=str(index), compound=tk.TOP, bd=bd, \
            bg=color, width=width,image=thumbnail)
        b.pack(anchor=tk.CENTER, pady=(10,0), padx=(5,0))

        self.buttons[index] = b #store widget
        return b #return to caller

    def getWidget(self, *args):
        index = args[0]
        return self.buttons[index]

    def deleteWidget(self, *args):
        index = args[0]
        self.buttons[index].pack_forget()
        del self.buttons[index]

        self._refresh()

    def isEmpty(self):
        return len(self.buttons) == 0

    def getWidgets(self):
        return self.buttons