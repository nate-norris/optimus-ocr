import abc
from tkinter import ttk as ttk
import tkinter as tk

from gui_customization import GuiFonts

class AbsFrameBuilder(object):
    ######################################################
    #
    # initial creation of various frames in root window 
    # including adding and placing the widgets and initial method assignments
    #
    ######################################################
    __metaclass__ = abc.ABCMeta

    @abc.abstractmethod
    def frameSetup(self, root, screen_height, screen_width, row_weightings, col_weightings):
        pass

    @abc.abstractmethod
    def addFrame(self, name):
        pass

    @abc.abstractmethod
    def frameWidgets(self):
        pass

    @abc.abstractmethod
    def frameLayout(self):
        pass

    @abc.abstractmethod
    def frameLogic(self):
        pass
    
    def frameCreator(self, root, name, r, c, py=0, px=0, ipy=0, ipx=0, rs=1,
        cs=1, s='nsew'):
        ''' add a frame at specified location to root
        Params:
            name - string name of frame
            r - row index
            c - column index
            py - pady
            px - padx
            ipy - internal padding y
            ipx - internal padding x
            rs - row span
            cs - column span
            s - sticky
            bg - background color
        Returns: tk Frame object
        '''
        self.root = root
        self.fonts = GuiFonts(self.root) #builders have access to colors

        frame = ttk.Frame(root, name=name) #bind frame to root
        frame.grid(row=r, rowspan=rs, column=c, columnspan=cs, sticky=s, pady=py, padx=px, \
            ipady=ipy, ipadx=ipx) #grid layout

        return frame

    def addInternalBuilder(self, root, builder_name_dict, height, width):
        ''' implement when using internal builders within a builder ie notebooks
        Param: 
            root - parent root for variable frame binding
            builder_name_dict - (Dict) name is key builder object is value
            height - (int) pixels height
            width - (int) pixels width
        Returns: builders (list) of all builder objects created
        '''
        builders = list()
        for name, builder_obj in builder_name_dict.items():

            builder = builder_obj
            #weightings not required
            builder.frameSetup(root, height, width, None, None)
            builder.addFrame(name)
            builder.frameWidgets()
            builder.frameLayout()

            builders.append(builder)#add to list
        
        return tuple(builders) #return builders
    
    def update(self, additional=False):
        ''' attempt to update root or other widgets
        Param - additional (Widget) that can be updated
        '''
        self.root.update()
        self.root.update_idletasks()

        if additional:
            additional.update()
            additional.update_idletasks()

    def _getFrameDimensions(self, height, width, r_weights, c_weights, r, c, rs, cs):
        ''' calculates window frames added at rows and columns based off weighting and desktop
        Param:
            height - screen height
            width - screen width
            r_weights - (list) weightings for rows up to 100 percent
            c_weights - (list) weightings for columns for 12 column grid
            rs - row spans for the individual builder frame
            cs - column sapn for the individual builder frame
        '''
        #height calculation
        frame_height = 0
        add_count = 0
        for index, weight in enumerate(r_weights):
            if index >= r and add_count != rs:
                frame_height += (weight / 100 * height)
                add_count += 1
        #width calculation
        frame_width = 0
        add_count = 0
        for index, weight in enumerate(c_weights):
            if index >= c and add_count != cs:
                frame_width += (weight / 12 * width)
                add_count += 1

        return (int(frame_height), int(frame_width)) #return frame calculation