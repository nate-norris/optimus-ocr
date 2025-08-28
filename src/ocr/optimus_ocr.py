

import tesserocr

from block_data import BlockData

class OptimusOCR(object):
    ######################################################
    # perform Optical Character Recognition
    # class must be given a PIL (TIFF preferred) image
    # uses Tesseract engine to detect characters from tesserocr C api wrapper
    # creates objects at data extracted level RIL.BLOCK and RIL.WORD
    ######################################################

    def __init__(self):
        import os
        #tessdata, tessdata-master, tessdata_best-master
        self.tessdata = os.getcwd() + '\\ocr\\tessdata_best-master'
        #tesserocr C api access object
        self.api = tesserocr.PyTessBaseAPI(path=self.tessdata, \
            lang='eng', psm=tesserocr.PSM.AUTO_OSD, \
            oem=tesserocr.OEM.DEFAULT, init=True)

    def getImageData(self, pil_image):
        ''' single access to block data with disconnect from api after finished
        Param:
            pil_image: PIL tiff image, current image to ocr
        Return:
            BlockData object on success
            None on failure
        '''
        self._setImage(pil_image) #recognize image
        block_data = self._getOCRData() #get data
        self._disconnect() #disconnect
        
        return block_data

    def _disconnect(self):
        ''' disconnect from tesserocr C api '''
        self.api.End()

    def _setImage(self, image):
        ''' update the image that will be used for ocr
        Param:
            image - PIL tiff image
        '''
        #free memory and forget adaptive data to reduce error then set image
        self.api.ClearAdaptiveClassifier()
        # recognize image will ocr image and allow us to iterate
        self.api.SetImage(image)
        self.api.Recognize(timeout=0)

    def _getOCRData(self):
        ''' get data associated to image
        prereq: image must have been set and recognized
        Return
            BlockData object on success
            None on failure
        '''

        #iterate results and create block data
        block_data = self._blockIterator(BlockData()) #set block level
        block_data = self._wordIterator(block_data) #set word level

        #return block data if any
        if block_data:
            return block_data
        else:
            return None

    def _blockIterator(self, block_data):
        result_iterator = self.api.GetIterator()
        block_level = 0 #iterator block level
        for e in tesserocr.iterate_level(result_iterator, tesserocr.RIL.BLOCK):
            try:
                block_type = e.BlockType()
                box = e.BoundingBox(tesserocr.RIL.BLOCK)
                block_text = e.GetUTF8Text(tesserocr.RIL.BLOCK)

                #save block if words exist in block
                count = len(OptimusOCR.\
                    splitStringBySpaceAndNewline(block_text))
                if count != 0: 
                    block_data.addBlock(block_level, block_type, box, block_text, count)

                block_level += 1 #increase block index
            except RuntimeError:
                return #no text found

        return block_data

    def _wordIterator(self, block_data):
        block_level = 0
        word_id = 0
        result_iterator = self.api.GetIterator()
        for e in tesserocr.iterate_level(result_iterator, tesserocr.RIL.WORD):
            try:
                #get text from image and remove whitespace
                text = e.GetUTF8Text(tesserocr.RIL.WORD).strip()
            
                block_type = e.BlockType()
                box = e.BoundingBox(tesserocr.RIL.WORD)
                if 'b_'+str(block_level) in block_data.data:
                    # add the word to the block
                    block_data.addWord(block_level, word_id, block_type, box, text)
                    word_id += 1

                # next block/word indexes if at end of block
                if e.IsAtFinalElement(tesserocr.RIL.BLOCK, tesserocr.RIL.WORD):
                    word_id = 0
                    block_level += 1
            except RuntimeError:
                return # no text found

        return block_data
    
    @staticmethod
    def splitStringBySpaceAndNewline(string):
        ''' split a string into list by words
        when character detected that is not within ASCII character range ASCII
            a new word is then recognized
        Param:
            string - (str) string to split
        Returns:
            (list) of split strings
        '''
        words = []
        word = ''
        for char in string:
            ascii_int = ord(char) #ascii integer value of char
            #accepted unicode ascii chars (dec) 33 -126
            if ascii_int >= 33 and ascii_int <= 126:
                word += char #add accepted char to word
            else:
                #new line,etc has been reached so add the word
                if word != '':
                    words.append(word)
                    word = ''
        return words

    