import abc
from collections import OrderedDict
from gui_customization import GuiColors


class BlockData(object):
    ######################################################
    # contains Block/Word objects
    # directly associated to RIL.BLOCK and RIL.WORD levels in
    #   Tesseract engine during OCR
    # controls creation and access to these objects through iteration
    ######################################################

    def __init__(self):
        self.data = OrderedDict()

    def addBlock(self, block_level, block_type, box, block_text, count):
        ''' add a block to data
        Param:
            block_level - RIL Block level
            block_type - type of Block that Word is in
            box - bbox of Block pixel
            block_text - string of all Words.text in Block
            count - count of words
        '''
        block_id = 'b_'+str(block_level) #block id
        #block object
        block_obj = Block(block_id, block_level, block_type, box, block_text, count)

        #add block to OrderedDict
        self.data[block_id] = block_obj

    def addWord(self, block_level, word_id, block_type, box, text):
        ''' add a word to specific block object stored in self.data
        Param:
            block_level - Word block level
            word_id - Word index inside Block
            block_type - type of Block that Word is in
            box - bbox of Word pixel
            text - string of word without space/new lines
        '''
        block_id = 'b_'+str(block_level) #block level id
        block_word_id = block_id+'w_'+str(word_id) #word level id
        #word in block
        word_obj =  Word(block_word_id, block_level, block_type, box, text)

        #add word to block
        self.data[block_id].addWord(block_word_id, word_obj)

    def updateBoundaries(self, ratio):
        ''' set boundaries for Blocks/Words
        allow Blocks to be slightly larger than their actual adjusted size
        Param:
            ratio - (float) ratio of actual image dimensions
        '''
        for _, block in self.data.items():
            b = [int(dimension*ratio) for dimension in block.box]
            #make blocks slightly larger
            b[0] -= 3 #left
            b[1] -= 3 #top
            b[2] += 3 #right
            b[3] += 3 #bottom
            block.updateBox(b)
            for _, word in block.words.items():
                b = [int(dimension*ratio) for dimension in word.box]
                word.updateBox(b)

    def __repr__(self):
        ''' currently only outputs text data at block level
        '''
        
        if len(self.data) > 0:
            text = ''
            for _, block in self.data.items():
                text += block.text + '\n\n'
            return text
        else:
            return'Empty dataset.'


class BoundaryBox(object):
    ######################################################
    # contains attributes/methods/states common amongst both Blocks/Words
    ######################################################
    __metaclass__ = abc.ABCMeta

    def __init__(self, level, block_type, box, text):
        '''
        Param:
            level - (int) block level
            block_type - tesseract.PageIterator.BlockType
            box - (tuple) of (x1, y1, x2, y2)
            text - (str) of text inside box
        '''
        self.level = level #block level
        self.block_type = block_type
        self.box = box #left, top, right, bottom
        self.text = text

        self._iterating = False #both blocks and words can be iterated
        self.visible = False #currently in view
        self._selected = False #selected
        self._deselected = True #not selected
        
        #assigned border color standard
        self._color = None
        #block with adjusted pixels
        self.box2 = [None]*4

    def updateBox(self, box_list):
        ''' canvas correct box boundary '''
        self.box2 = box_list #left, top, right, bottom

    @property
    def iterating(self):
        return self._iterating
    @iterating.setter
    def iterating(self, boolean):
        self._iterating = boolean
        self._updateColor()

    @abc.abstractmethod
    def _updateColor(self):
        pass

class Block(BoundaryBox):
    ######################################################
    # Block object inheriting from BoundaryBox
    # will contain its own states as well as Word objects associated to it
    ######################################################
    def __init__(self, block_id, level, block_type, box, text, text_count):
        '''
        Param:
            block_id - (str) combines 'b_' and level
            level - (int) block level
            block_type - tesseract.PageIterator.BlockType
            box - (tuple) of (x1, y1, x2, y2)
            text - (str) of text inside box
            text_count - (int) number of words in text
        '''
        BoundaryBox.__init__(self, level, block_type, box, text)
        self.block_id = block_id
        self.count = text_count
        self.words = OrderedDict() #contains Word objects
        self._updateColor()

    def addWord(self, word_id, word):
        ''' add word object to current block
        Param: word (Word) object
        '''
        self.words[word_id] = word
    
    def _updateColor(self):
        if self._iterating:
            self.color = GuiColors.AMBER
        elif self._selected:
            self.color = GuiColors.BLUE
        elif self._deselected:
            self.color = GuiColors.RED

    def getKeyStatus(self, key):
        ''' return state of Word based off key
        Param:
            key - (string) of iterating/selected/deselected/
        Return
            (Boolean)
        '''
        if key == 'iterating':
            return self._iterating
        elif key == 'selected':
            return self._selected
        elif key == 'deselected':
            return self._deselected
        
        return None #improper key
    
    @property
    def selected(self):
        return self._selected
    @selected.setter
    def selected(self, boolean):
        self._selected = boolean
        self._updateColor()

    @property
    def deselected(self):
        return self._deselected
    @deselected.setter
    def deselected(self, boolean):
        self._deselected = boolean
        self._updateColor()

class Word(BoundaryBox):
    ######################################################
    # individual word objects returned from OCR at RIL.WORD level
    # contains state info on selection type 
    ######################################################
    def __init__(self, word_id, level, block_type, box, text):
        '''
        Param:
            word_id - (str) combines 'b_' + block level + 'w_' and word index
            level - (int) block level
            block_type - tesseract.PageIterator.BlockType
            box - (tuple) of (x1, y1, x2, y2)
            text - (str) of text inside box
        '''
        BoundaryBox.__init__(self, level, block_type, box, text)

        self.word_id = word_id
        #priorities unique to Word
        self._last_selected = False
        self._column_match = False
        self._extracted = False

        self._updateColor()

    def _updateColor(self):

        if self._extracted:
            self.color = GuiColors.BLACK 
        elif self._iterating:
            self.color = GuiColors.AMBER
        elif self._last_selected:
            self.color = GuiColors.BLUE
        elif self._column_match:
            self.color = GuiColors.DARK_BLUE
        elif self._selected:
            self.color = GuiColors.BLUE
        elif self._deselected:
            self.color = GuiColors.RED

    def getKeyStatus(self, key):
        ''' return state of Word based off key
        can call this method with specified order in mind
        Param:
            key - (string) of iterating/selected/deselected/extracted/lastselected/columnmatch
        Return
            (Boolean)
        '''
        if key == 'extracted':
            return self._extracted
        elif key == 'iterating':
            return self._iterating
        elif key == 'last_selected':
            return self._last_selected
        elif key == 'column_match':
            return self._column_match
        elif key == 'selected':
            return self._selected
        elif key == 'deselected':
            return self._deselected
        
        return None #improper key

    @property
    def extracted(self):
        return self._extracted
    @extracted.setter
    def extracted(self, boolean):
        self._extracted = boolean
        if self._extracted: #remove all other states
            self._iterating = False
            self._last_selected = False
            self._column_match = False
            self._selected = False
            self._deselected = False

        self._updateColor()

    @property
    def last_selected(self):
        return self._last_selected
    @last_selected.setter
    def last_selected(self, boolean):
        if self._extracted: #dont update if extracted
            return
        self._last_selected = boolean
        self._updateColor()
    
    @property
    def column_match(self):
        return self._column_match
    @column_match.setter
    def column_match(self, boolean):
        if self._extracted: #dont update if extracted
            return
        self._column_match = boolean
        self._updateColor()

    @property
    def selected(self):
        return self._selected
    @selected.setter
    def selected(self, boolean):
        if self._extracted: #dont update if extracted
            return
        self._selected = boolean
        self._updateColor()

    @property
    def deselected(self):
        return self._deselected
    @deselected.setter
    def deselected(self, boolean):
        if self._extracted: #dont update if extracted
            return
        self._deselected = boolean
        self._updateColor()