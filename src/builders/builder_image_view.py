import tkinter as tk
from tkinter import ttk as ttk
from collections import OrderedDict

from builders.builder_abstract import AbsFrameBuilder
from ocr_selector import OCRSelector
from gui_customization import GuiColors

class ImageViewBuilder(AbsFrameBuilder):
    ######################################################
    #
    # builder pattern implemented for image view and boundary OCR boxes
    # displays representative image of current working image
    # displays all boundary box detections of words and reflects current state
    # handles area selection object on canvas
    #
    ######################################################
    # ------------ builder setup ----------------------------------------

    def frameSetup(self, root, screen_height, screen_width, row_weightings, col_weightings):
        self.row = 0
        self.col = 1
        self.row_span = 2
        self.col_span = 1

        # boundary rectangle priorities
        self.block_priority = True
        #key: priority type, value: (on/off, bold or not)
        self.word_priorities = OrderedDict([('extracted',[True, False]), \
            ('iterating',[True, True]), ('last_selected',[True, True]), \
            ('column_match',[True, False]), ('selected',[True, False]), \
            ('deselected',[True, False])])

        self.root = root
        self.height, self.width = self._getFrameDimensions(screen_height, screen_width, \
            row_weightings, col_weightings, self.row, self.col, self.row_span, self.col_span)

    def addFrame(self, name):
        self.frame = super().frameCreator(self.root, name, self.row, \
            self.col, rs=self.row_span, cs=self.col_span)
        self.frame.pack_propagate(False) #stop widgets from resizing the frame
        
    def frameWidgets(self):
        self.canvas = tk.Canvas(self.frame, height=self.height, width=self.width, \
            bd=0, highlightthickness=0, bg=GuiColors.GREY_BLUE) #hold ocr selection and image canvas
        
        self.clearCanvas()

    def frameLayout(self):
        self.canvas.pack()
    
    def frameLogic(self, logic):
        self.logic = logic #keep reference

    # ---------------canvas display ---------------------------------------
    def clearCanvas(self):
        ''' remove all objects on canvas from memory
        only needed if removing the current image from view
        or setting new image
        '''
        self.ocr_selector = None
        #always set if an image is selected
        self.wi = None 
        self.canvas_image = None

        #reset canvas
        self.canvas.delete('all')
        self.inner_canvas = None

        #reset reference for data
        self.last_word_selected = None

    def setOcrSelector(self, is_on):
        ''' turn on the word ocr selector object in canvas if available
        Param: is_on (bool)
        Returns:
            (bool) True if update made, False otherwise
        '''
        if self.ocr_selector:
            self.ocr_selector.enable(decision=is_on)
            return True
        else: #no ocr selector to update
            return False

    def displayUpload(self, wi, ocr_selector_on):
        ''' display the selected image on main canvas, boundary boxes will be updated if they exist
        Param: 
            wi - currently selected WorkingImage object
            ocr_selector_on - whether area selector is on
        '''
        self.clearCanvas() #remove canvas objects
        self.wi = wi
        self.canvas_image =  self.wi.canvas_image # representative image that fits on canvas

        #create inner canvas to hold 
        self.inner_canvas = tk.Canvas(self.canvas, width=self.canvas_image.width(), \
            height=self.canvas_image.height(), highlightthickness=0, bd=0)
        self.canvas.create_window(int(self.width/2), int(self.height/2), \
            width=self.canvas_image.width(), height=self.canvas_image.height(),
            anchor=tk.CENTER, window=self.inner_canvas)

        #put image on canvas
        self.inner_canvas.create_image(self.canvas_image.width()/2, self.canvas_image.height()/2, \
            image=self.canvas_image) #center of inner canvas has same w/h as image
        self.inner_canvas.img = self.canvas_image  # Keep reference.

        # set ocr selector for current image size
        self.ocr_selector = OCRSelector(self.inner_canvas, self._changeWordStateInAreaSelected)
        if ocr_selector_on: #enable ocr selector if desired by user
            self.ocr_selector.enable(decision=True)

        self.createRectangles() #display data if there is any

    def createRectangles(self, wi=None, index=None):
        ''' display all canvas rectangles associated to ocr'd images
        called upon a change in image ocr text detection
        bind all methods to blocks/words
        rectangles will all be in deselected state
        
        Param: only pass WorkingImage or index not both!
            wi: WorkingImage
            index: (int) of WorkingImage index
        '''
        def getWorkingImageData(wi, index):
            ''' helper to get working_image data 
            Return:
                BlockData 
                    if wi has data, index = self.wi.index and has data 
                    or self.wi contains data
                None otherwise
            '''
            #both working image and index passed
            if wi and index:
                return None #can only pass one
            elif wi: #working image passed
                return wi.block_data #can be None or BlockData
            elif index: #index passed
                if self.wi:
                    if self.wi.index == index:
                        return self.wi.block_data #can be None or BlockData
                else:
                    return None
            else: #no params passed get current working image
                return self.wi.block_data #can be None or BlockData

        #data will be reassigned
        # self.wi.block_data = getWorkingImageData(wi, index)
        block_data = getWorkingImageData(wi, index)

        #create rectangles, DO NOT display
        if self.wi and block_data:
            self.wi.block_data = block_data
            # create and bind the rectangle methods, color is reflective of state
            #block rectangles
            for block_id, block in self.wi.block_data.data.items():
                self.inner_canvas.create_rectangle(block.box2, fill='', \
                    outline=block.color, activewidth=3, width=1, tags=block_id, state=tk.HIDDEN)
                self.inner_canvas.tag_bind(block_id, '<Button-1>', self._boundaryBlockSelected, add=None)
                #word rectangles
                for word_id, word in block.words.items():
                    self.inner_canvas.create_rectangle(word.box2, fill='', \
                        outline=word.color, activewidth=3, width=1, tags=word_id, state=tk.HIDDEN)
                    self.inner_canvas.tag_bind(word_id, '<Button-1>', self._boundaryWordSelected, add=None)

        #display rectangles
        self.hideUnhideRectangles()

    def updatePriorities(self, block=None, extracted=None, iterating=None, last_selected=None, \
        column_match=None, selected=None, deselected=None):
        '''
        change of priority state has occured, update priorities
        reflect boundary rectangle changes on canvas
            Block Params....
                block - hide or show blocks
            Word Params.....
                extracted - hide or show words were already extracted
                iterating - hide or show words currently iterating
                last - hide or show last manual selection
                column - hide or show column type matching words
                selected - hide or show selected words
                deselected - hide or show words that aren't selected, priorty or extracted
        '''

        # block priority
        if block != None:
            self.block_priority = block
        #word priorities
        if extracted != None:
            self.word_priorities['extracted'][0] = extracted
        if iterating != None:
            self.word_priorities['iterating'][0] = iterating
        if last_selected != None:
            self.word_priorities['last_selected'][0] = last_selected
        if column_match != None:
            self.word_priorities['column_match'][0] = column_match
        if selected != None:
            self.word_priorities['selected'][0] = selected
        if deselected != None:
            self.word_priorities['deselected'][0] = deselected

        # reflect rectangle canvas changes
        self.hideUnhideRectangles()

    def hideUnhideRectangles(self):
        '''
        change hidden state of canvas rectangles depending upon priority selection from
        state tk.NORMAL to tk.HIDDEN depending on priorities
        '''
        def getWordPriority(word_o):
            ''' get priority of Word
            Param: wod_o (Word)
            Return: (string) key on success, None on failure
            '''
            for priority_key, priority_vals in self.word_priorities.items():
                if word_o.getKeyStatus(priority_key) and priority_vals[0]:
                    return priority_key
            return None

        # no working image data so don't hide/unhide
        if not self.wi:
            return
        elif not self.wi.block_data:
            return

        #show or hide blocks
        for block_id, block_o in self.wi.block_data.data.items():
            #hide or unhide all blocks unless currently iterating
            if not self.block_priority and not block_o.iterating: 
                self.inner_canvas.itemconfig(block_id, state=tk.HIDDEN)
                block_o.visible = False
            else: 
                #show the block on canvas, 
                # will display iterating blocks even if block is False
                self.inner_canvas.itemconfig(block_id, state=tk.NORMAL, outline=block_o.color)
                block_o.visible = True

            #show or hide words
            word_priority = None
            for word_id, word_o in block_o.words.items():
                word_priority = getWordPriority(word_o)

                #hide or unhide the word
                if word_priority:
                    self.inner_canvas.itemconfig(word_id, state=tk.NORMAL, outline=word_o.color)
                    word_o.visible = True
                else:
                    self.inner_canvas.itemconfig(word_id, state=tk.HIDDEN)
                    word_o.visible = False      

    def _changeWordStateInAreaSelected(self, start_end):
        ''' change Word status based off selected area
        select area come from OCRSelector
        canvas rectangles updated in swapLastWordSelected()
        DOES NOT set last word as last selected
        Param:
            start_end - tuple of start and end points
                ex: ((20, 5), (4, 5))
        '''
        if not self.wi.block_data:
            return # no data set for working image

        #determine order of x and y points
        start, end = start_end
        #set x
        if start[0] <= end[0]:
            x1, x2 = start[0], end[0]
        else:
            x1, x2 = end[0], start[0]
        #set y
        if start[1] <= end[1]:
            y1, y2 = start[1], end[1]
        else:
            y1, y2 = end[1], start[1]
       
        # new_last_word_selected = None #track last word in area
        for _, block_o in self.wi.block_data.data.items():
            for word_id, word in block_o.words.items():
 
                #alter word and boxes if within selected area
                l, t, r, b = word.box2
                #word has been selected
                if (l >= x1 and l <= x2) and (t >= y1 and t <= y2) \
                    and (r <= x2 and r >= x1) and (b <= y2 and b >= y1) \
                    and not word.extracted:
                    word.selected = True #set state and update color
                    word.deselected = False
                    #update this specific boundary box
                    self.inner_canvas.itemconfig(word_id, outline=word.color)
                    # new_last_word_selected = word #keep reference of last set
        
        #set last word status
        #NEED to modify to de iterate last if implementing
        # if new_last_word_selected != None and not new_last_word_selected.extracted:
        #     self.swapLastWordSelected(new_word_selected=new_last_word_selected)

    def swapLastWordSelected(self, new_word_selected=None):
        ''' will turn last selected to no longer selected
        new last selected will take the place of previous last selected if supplied
        last selected will be bolded, last selected text will be updated appropriately
        Param:
            new_word_selected: (Word) of new last selected object
        '''
        
        # make last selected no longer last selected
        if self.last_word_selected:
            #change last word state
            last_word = self.last_word_selected
            last_word.last_selected = False
            
            if not new_word_selected:
                #setup for next word selected
                last_word.selected = False
                last_word.deselected = True
                self.logic.builders['ocr_main'].setLastWordText('')

            #draw old previous block without bold
            self.inner_canvas.delete(last_word.word_id) #remove larger previous rect
            self.inner_canvas.create_rectangle(last_word.box2, fill='', \
                outline=last_word.color, state=tk.HIDDEN, \
                activewidth=3, width=1, tags=last_word.word_id)
            self.inner_canvas.tag_bind(last_word.word_id, '<Button-1>', \
                self._boundaryWordSelected, add=None) #rebind event

            self.last_word_selected = None

        #new word provided and its not the same as the last word
        if new_word_selected:
            #update new word status
            new_word_selected.last_selected = True
            new_word_selected.selected = True
            new_word_selected.deselected = False
            
            self.inner_canvas.delete(new_word_selected.word_id) #remove standard rect
            enlarged_box = list()
            for val in new_word_selected.box2:
                enlarged_box.append(val)
            enlarged_box[0] -= 3
            enlarged_box[1] -= 3
            enlarged_box[2] += 3
            enlarged_box[3] += 3
            self.inner_canvas.create_rectangle(enlarged_box, fill='', \
                outline=new_word_selected.color, state=tk.HIDDEN, \
                activewidth=4, width=3, tags=new_word_selected.word_id)
            self.inner_canvas.tag_bind(new_word_selected.word_id, '<Button-1>', \
                self._boundaryWordSelected, add=None) #rebind event

            #update last word text
            ocr_b = self.logic.builders['ocr_main']
            ocr_b.setLastWordText(new_word_selected.text)
            #set as iterating if needed
            if ocr_b.auto_iterate_last.get():
                #make this word iterating
                new_word_selected.iterating = True
                #set this word as starting point in iterator
                ocr_b.iterateMethod(ocr_b.iterator.getStartingPoint)

            self.last_word_selected = new_word_selected #update reference

        self.hideUnhideRectangles()

    def _boundaryBlockSelected(self, event):
        ''' select or deselect all words in a block 
        no possible way to enter this method without the data existing
        updates to widget occur from the last word in block selected
        DOES NOT select last word as last selected
        Param:
            event: widget that caused block selection
        '''
        #get block that made selection
        item = event.widget.find_withtag('current')[0]
        tag = event.widget.gettags(item)[0]
        block = self.wi.block_data.data[tag]

        # swap block selected status
        block.selected = not block.selected #switching block status
        event.widget.itemconfig(tag, outline=block.color) #update block color
        
        # new_last_word_selected = None #track last word in area
        # last_block_word = None
        last_word_in_box = False #remove last word status if in block
        for tag_word, word_o in block.words.items():
            # deselect last word if in block
            if self.last_word_selected:#last word exists
                if word_o == self.last_word_selected: #last word is in block
                    last_word_in_box = True

            word_o.selected = block.selected #select or deselect each word
            word_o.deselected = not block.selected
            event.widget.itemconfig(tag_word, outline=word_o.color) #update word color
            # last_block_word = word_o #keep reference of last set
        
        #ensure iterating is properly implented if reimplementing
        # if block.selected and last_block_word.selected and \
        #     not last_block_word.extracted:
        #     self.swapLastWordSelected(new_word_selected=last_block_word)
        # elif not block.selected and last_word_in_box: #deselect last selected
        #     self.swapLastWordSelected() #no last word

        if not block.selected and last_word_in_box: #deselect last selected
            self.swapLastWordSelected() #no last word
   

    def _boundaryWordSelected(self, event):
        ''' select or deselect specific word
        no possible way to enter this method without the data existing
        this is bound to every Word shown so will be called when selecting a Word boundary rectangle
        Param:
            event: widget that caused word selection
        '''
        item = event.widget.find_withtag('current')[0]
        tag = event.widget.gettags(item)[0] #current tag id
        block, word = tag.split('w')
        word = self.wi.block_data.data[block].words[tag] #the word selected

        if not word.selected and not word.extracted: #selecting
            self.swapLastWordSelected(new_word_selected=word)
        else: #word is already selected
            if word == self.last_word_selected: #remove last selection if same word
                self.swapLastWordSelected()
            else: #make last selected if not already
                if not word.extracted:
                    self.swapLastWordSelected(new_word_selected=word)

    def setIteratingBlockWord(self, prev_block, prev_word, start_block, start_word):
        ''' display a block and word as iterating: amber highlight
        remove last iterating block and word, will go to previous state
        Param:
            prev_block - (Block or None) previous iterating block
            prev_word - (Word or None) previous iterating word
            start_block - (Block or None) current iterating block
            start_word - (Word or None) current iterating block
        '''
        
        if prev_block and prev_word:
            self.inner_canvas.itemconfig(prev_block.block_id, outline=prev_block.color)
            self.inner_canvas.itemconfig(prev_word.word_id, outline=prev_word.color)
        
        if start_block and start_word:
            self.inner_canvas.itemconfig(start_block.block_id, outline=start_block.color)
            self.inner_canvas.itemconfig(start_word.word_id, outline=start_word.color)

        #update the GUI
        self.hideUnhideRectangles()

    def drawExtractionBoundary(self, outer_boundary):
        ''' remove previous extracting boundary and draw next for outer box only
        Param:
            highs - (list) canvas adjusted outer word coordinates
                [x1, y1, x2, y2]
        '''
        self.clearLastBoundary()
        # new rectangles
        self.inner_canvas.create_rectangle(outer_boundary, fill='', \
            outline=GuiColors.AMBER, width=3, tags='outer')

    def clearLastBoundary(self):
        ''' clear extraction canvas box '''
        try:
            self.inner_canvas.delete('outer')
        except AttributeError:
            pass #no outer boundary box

    def drawExtractionWord(self, boundary):
        self.clearLastWord()
        # new rectangles
        self.inner_canvas.create_rectangle(boundary, fill='', \
            outline=GuiColors.RED, width=1, tags='inner')

    def clearLastWord(self):
        ''' clear last word boundary in extraction boundary if any '''
        try:
            self.inner_canvas.delete('inner')
        except AttributeError:
            pass # no inner word boundary box


