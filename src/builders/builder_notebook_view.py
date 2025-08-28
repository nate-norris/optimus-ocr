import tkinter as tk
from tkinter import ttk as ttk

from builders.builder_abstract import AbsFrameBuilder
#builders in notebook
from builders.builder_ocr_view import OCRViewBuilder
from builders.builder_alter_image_view import AlterImageViewBuilder

class NotebookViewBuilder(AbsFrameBuilder):
    ######################################################
    #
    # builder pattern implemented for a tk.Notebook
    # notebook contains photo manipulation (alter_image) and 
    #   ocr table extract (ocr_main) Builder tabs
    # enables and disables widgets appropriately in each tab
    #
    ######################################################

    def frameSetup(self, root, screen_height, screen_width, row_weightings, col_weightings):
        self.row = 0
        self.col = 2
        self.row_span = 2
        self.col_span = 1

        self.root = root
        self.height, self.width = self._getFrameDimensions(screen_height, screen_width, \
            row_weightings, col_weightings, self.row, self.col, self.row_span, self.col_span)

    def addFrame(self, name):
        self.frame = super().frameCreator(self.root, name, self.row, \
            self.col, rs=self.row_span, cs=self.col_span)
        self.frame.pack_propagate(False) #stop widgets from resizing the frame

    def frameWidgets(self):

        self.notebook = ttk.Notebook(self.frame, height=self.height,\
            padding=0, width=self.width)

        # self.alter_builder = self._createAlterImageBuilder()
        builders = {'ocr_main': OCRViewBuilder(), 'alter_image': AlterImageViewBuilder()}
        self.ocr_builder, self.alter_builder = \
            super().addInternalBuilder(self.notebook, builders, self.height, self.width)

    def frameLayout(self):
        self.notebook.add(self.ocr_builder.frame, text='Data Extraction')
        self.notebook.add(self.alter_builder.frame, text='Photo Manipulation')
        
        self.notebook.select(0)

        sep = ttk.Separator(self.frame, orient=tk.VERTICAL)
        sep.pack(fill=tk.Y, side=tk.LEFT)
        self.notebook.pack(side=tk.RIGHT)

    def frameLogic(self, logic):
        self.logic = logic
        self.logic.registerBuilder(self.ocr_builder)
        self.logic.registerBuilder(self.alter_builder)

        #pass logic to internal builders
        self.ocr_builder.frameLogic(self.logic)
        self.alter_builder.frameLogic(self.logic)

        self.enableNotebook(is_ocr=True, is_alter=True, enabled=False) #start up disabled

    def enableNotebook(self, is_ocr=True, is_alter=True, enabled=False):
        builders = list()
        if is_ocr:
            builders.append(self.ocr_builder)
        if is_alter:
            builders.append(self.alter_builder)
        
        state = 'enable' if enabled else 'disabled'

        #enable disable builders
        for builder in builders:
            frame = builder.frame
            for child in frame.winfo_children():
                try:
                    #standard widget in main frame
                    child.configure(state=state)
                except:
                    #formatted inner frame widgets
                    frame_inner = child
                    for child_inner in frame_inner.winfo_children():
                        try:
                            
                            child_inner.configure(state=state)
                        except:
                            pass