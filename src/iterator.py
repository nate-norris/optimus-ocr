from collections import OrderedDict

class BlockWordIterator(object):
    ######################################################
    # explore Block/Word data by allowing access to step through
    # stepping through Block/Words is entirely dependent on user priorities
    # basic functionality includes starting iteration, next/previous block
    #     reiterating over a block, going to the next/previous word 
    # ONLY state that BlockWordIterator can alter is it's iterating status
    ######################################################
    
    def __init__(self, caller):
        self.caller = caller #outer caller
        self.block_data = None
        self.iterating_block = None
        self.iterating_word = None

        #priorities of iteration
        self.priorities = {'last_selected':True, 'column_match':True, 'selected':True, \
            'deselected':True} #ignore block/extraction priorities as will still iterate

    # WORKING IMAGE SETUP ---------------------------------------------------
    def clearIterator(self):
        ''' reset iterator and all block data from OCR '''
        # self.wi = None #working image that is currently being extracted
        self.block_data = None
        self.deIterateLast() #reset current iterating block/word

    def newData(self, block_data):
        ''' new data for iterating has been supplied and status' reset
        called when same image has been OCR'd
        Param:
            block_data: BlockData object
        '''
        self.block_data = block_data
        self.deIterateLast()

    def updatePriorities(self, last, column, selected, deselected):
        ''' update iterating priorities dictionary
        Param: (Booleans) last, column, selected, deselected
        '''
        #user defined priorities of iteration
        tup = (last, column, selected, deselected)
        for i, k in enumerate(self.priorities.keys()):
            self.priorities[k] = tup[i]

    # ITERATING HELPER METHODS -----------------------------------------------------------
    def deIterateLast(self):
        ''' reset the last saved iterating block and word state
        no longer store last iterating
        '''
        
        #no need to reset if not set already
        if self.iterating_block and self.iterating_word:
            self.iterating_block.iterating = False
            self.iterating_word.iterating = False
            self.iterating_block = None
            self.iterating_word = None

    def _getIteratingBlockWord(self, block=None, reversed_words=False):
        ''' get the first block and word that matches user priorities for iterating 
        Param:
            block - (Block) if supplied only check this block
            reversed_words - (Boolean) if True iterate words in blocks from
                last Word to first Word in block. Otherwise iterate forward.
                ie: user is iterating backwords
        '''

        if block:
            block_levels = (block, ) 
        else:
            block_levels = tuple(self.block_data.data.values())

        for priority_key, priority in self.priorities.items():
            if priority == False: #skip deselected priorities
                continue

            #find first occurance of highest priority
            for block_o in block_levels:
                #user is iterating backwards: reverse next available
                if reversed_words: 
                    words = OrderedDict()
                    for k, v in reversed(block_o.words.items()):
                        words[k] = v
                else: #user iterating forward
                    words = block_o.words 
                for _, word_o in words.items():
                    if word_o.getKeyStatus(priority_key) and not word_o.extracted:
                        block_o.iterating = True
                        word_o.iterating = True
                        return (block_o, word_o)
        return (None, None) #no priority match

    def _getNextBlockNoSkip(self, prev_block, is_add=True):
        ''' get the preceding or latter block compared to current block
        will wrap to first or last block if block is at end/beginning of image
        Param:
            prev_block - (Block) current iterating Block
            is_add - (Boolean)
                if True going to latter Block
                if False going to previous Block
        Return:
            (Block) that will be iterating next
        '''
        if is_add:
            val = 1
            #error block id for adding
            replace_block_key = 'b_0'
        else:
            val = -1
            #error block id for decrementing
            #will set 'b_0' if there is only one block in data
            replace_block_key = next(reversed(self.block_data.data))

        try:
            next_level = prev_block.level + val
            next_block_key = 'b_'+str(next_level)
            #fail if out of bounds
            next_block = self.block_data.data[next_block_key]

        except KeyError:
            # next_block_key = 'b_0'
            next_block_key = replace_block_key
            next_block = self.block_data.data[next_block_key]

        return next_block        # go to next or previous block

    def _getNextBlock(self, prev_block, is_add=True):
        ''' get the preceding or latter block compared to current block
        will wrap to first or last block if block is at end/beginning of image
        Param:
            prev_block - (Block) current iterating Block
            is_add - (Boolean)
                if True going to latter Block
                if False going to previous Block
        Return:
            (Block) that will be iterating next
            or (None) if no 
        '''

        block_keys = list(self.block_data.data.keys()) #block_keys
        # reverse keys if needed
        if not is_add:
            block_keys.reverse()
        prev_block_id = prev_block.block_id
        bef_key = list()
        aft_key = list()
        passed_prev = False
        for key in block_keys:
            if key == prev_block_id:
                passed_prev = True
                continue #dont add this key
            
            if passed_prev:
                aft_key.append(key)
            else:
                bef_key.append(key)

        block_keys_ordered = aft_key + bef_key #new ordered keys

        # return the first block that has a valid Word
        for key in block_keys_ordered:
            block = self.block_data.data[key]
            for _, word_o in block.words.items():
                if not word_o.extracted:
                    return block
        return None #no valid block found


    def _iterateNextBlock(self, is_add=True):
        ''' go to preceding or latter block and return current and previous block/words
        Param:
            is_add - (Boolean)
                go to latter Block if True, preceding Block otherwise
        Return: (tuple)
                    ((previous block, previous word), (current block, current word))
        '''
        if not self.block_data or not self.iterating_block:
            return ((None, None), (None, None))

        #store and reset last iterating block/word
        prev_block, prev_word = self.iterating_block, self.iterating_word
        self.deIterateLast()
        #get the next block in iteration that contains a valid iterating word
        next_block = self._getNextBlock(prev_block, is_add=is_add)

        # get block/word in the next iterating block
        self.iterating_block, self.iterating_word = \
            self._getIteratingBlockWord(block=next_block)
        
        #return previous and current iterating block/word
        return ((prev_block, prev_word), (self.iterating_block, self.iterating_word))

    # ITERATING HANDLING -----------------------------------------------------------

    def getStartingPoint(self):
        ''' determine the appropriate block and word object to begin extraction based off priority
        reset last block, set the correct block/word status to iterating
        Return: (tuple)
                    ((previous block, previous word), (current block, current word))
        '''
        #store previous starting point and reset
        prev_block, prev_word = self.iterating_block, self.iterating_word
        self.deIterateLast()
        #no data reset any previous iterating objects
        if not self.block_data:
            return ((None, None), (None, None))
        # iterate through every word object and find the first match to a given priority
        self.iterating_block, self.iterating_word = self._getIteratingBlockWord()

        #return previous and current iterating block/word
        return ((prev_block, prev_word), (self.iterating_block, self.iterating_word)) 

    def decrementBlock(self):
        ''' go to preceding Block
        Return: (tuple)
                    ((previous block, previous word), (current block, current word))
        '''
        return self._iterateNextBlock(is_add=False)

    def incrementBlock(self):
        ''' go to latter Block
        Return: (tuple)
                    ((previous block, previous word), (current block, current word))
        '''
        return self._iterateNextBlock(is_add=True) 
        
    def restartBlock(self):
        ''' restart iteration on current Block
        will go to highest priority Word available
        Return: (tuple)
                    ((previous block, previous word), (current block, current word))
        '''
        if not self.block_data or not self.iterating_block:
            return ((None, None), (None, None))
        #store previous starting point and reset
        prev_block, prev_word = self.iterating_block, self.iterating_word
        self.deIterateLast()
        #get current iterating objects
        self.iterating_block, self.iterating_word = \
            self._getIteratingBlockWord(block=prev_block)

        return ((prev_block, prev_word), (self.iterating_block, self.iterating_word))

    def decrementWord(self):
        ''' go to the previous highest priority word and set as iterating, iterating in reverse
        will find a match in the current block before the current iterating word
        if no match will continue to previous blocks
        if still no match will check the words after the current iterating word in current block
        Return: (tuple)
                    ((previous block, previous word), (current block, current word))
        '''
        def matchInPreviousBlockPortion(prev_block, prev_word):
            ''' find a match in prev_block before prev_word index by order of priority
            Param:
                prev_block - (Block) previous iterating block
                prev_word - (Word) previous iterating word
            '''
            #first and last iterating index before current iterating word in block
            last_word_index = 0 #go to beginning of block
            #verify not at beginning of block
            prev_word_index = int(prev_word.word_id.split('w_')[1])
            if prev_word_index == 0:
                return (None, None) #no previous words to iterate
            else:
                start_word_index = prev_word_index - 1
            
            #iterate from next word until last in current block
            for priority_key, priority in self.priorities.items():
                if priority == False: #skip deselected priorities
                    continue
                for i in range(start_word_index, last_word_index-1, -1):
                    word_id = prev_block.block_id+'w_'+str(i)
                    word_o = prev_block.words[word_id]
                    if word_o.getKeyStatus(priority_key) and not word_o.extracted:
                        prev_block.iterating = True
                        word_o.iterating = True
                        return (prev_block, word_o) #match found
            return (None, None) #no match in current block

        def matchInLatterBlockPortion(prev_block, prev_word):
            ''' find a match in prev_block after prev_word index by order of priority
            Param:
                prev_block - (Block) previous iterating block
                prev_word - (Word) previous iterating word
            '''
            #current and last word index in current block
            #start at end of block
            start_word_index = int(next(reversed(prev_block.words)).split('w_')[1])
            #verify not at end of block
            prev_word_index = int(prev_word.word_id.split('w_')[1])
            if prev_word_index == start_word_index:
                return (None, None) #no latter words to iterate
            else:
                last_word_index = prev_word_index + 1

            #iterate from next word until last in current block
            for priority_key, priority in self.priorities.items():
                if priority == False: #skip deselected priorities
                    continue
                for i in range(start_word_index, last_word_index-1, -1):
                    word_id = prev_block.block_id+'w_'+str(i)
                    word_o = prev_block.words[word_id]
                    if word_o.getKeyStatus(priority_key) and not word_o.extracted:
                        prev_block.iterating = True
                        word_o.iterating = True
                        return (prev_block, word_o) #match found
            return (None, None) #no match in current block

        #no data or not word set as iterating
        if not self.block_data or not self.iterating_word:
            return ((None, None), (None, None))

        #store previous starting point and reset iterating block/word
        prev_block, prev_word = self.iterating_block, self.iterating_word
        self.deIterateLast()

        #find a match in current block preceding current iterating, will lower priority
        found_block, found_word = matchInPreviousBlockPortion(prev_block, prev_word)
        if found_block and found_word:
            self.iterating_block = found_block
            self.iterating_word = found_word
            #found_block is same as prev_block
            return ((prev_block, prev_word),(self.iterating_block, self.iterating_word))
            
        #find a match in other blocks, will lower priority
        next_block = prev_block
        while True:
            next_block = self._getNextBlock(next_block, is_add=False)
            if next_block is None: #no block available
                break
                # return ((None, None), (None, None))
            #exit if looped back to last iterating block
            if next_block.block_id == prev_block.block_id:
                break
            #check if a match in next block
            found_block, found_word = self._getIteratingBlockWord(block=next_block, reversed_words=True)
            if found_block and found_word:
                self.iterating_block = found_block
                self.iterating_word = found_word
                return ((prev_block, prev_word),(self.iterating_block, self.iterating_word))

        #find a match in current block after current iterating, will lower priority
        found_block, found_word = matchInLatterBlockPortion(prev_block, prev_word)
        if found_block and found_word:
            self.iterating_block = found_block
            self.iterating_word = found_word
            #found_block is same as prev_block
            return ((prev_block, prev_word),(self.iterating_block, self.iterating_word))

        #no match found after word or before word
        return ((None, None), (None, None))

    def incrementWord(self):
        ''' go to the next highest priority word and set as iterating
        will find a match in the current block after the current iterating word
        if no match will continue to additional blocks
        if still no match will check the words preceding the current iterating word in current block
        Return: (tuple)
                    ((previous block, previous word), (current block, current word))
        '''
        def matchInLatterBlockPortion(prev_block, prev_word):
            ''' find a match in prev_block after prev_word index by order of priority
            Param:
                prev_block - (Block) previous iterating block
                prev_word - (Word) previous iterating word
            '''
            #current and last word index in current block
            start_word_index = int(prev_word.word_id.split('w_')[1])
            last_word_index = int(next(reversed(prev_block.words)).split('w_')[1])
            #iterate from next word until last in current block
            for priority_key, priority in self.priorities.items():
                if priority == False: #skip deselected priorities
                    continue
                for i in range(start_word_index+1, last_word_index+1):
                    word_id = prev_block.block_id+'w_'+str(i)
                    word_o = prev_block.words[word_id]
                    if word_o.getKeyStatus(priority_key) and not word_o.extracted:
                        prev_block.iterating = True
                        word_o.iterating = True
                        return (prev_block, word_o) #match found
            return (None, None) #no match in current block

        def matchInPreviousBlockPortion(prev_block, prev_word):
            ''' find a match in prev_block before prev_word index by order of priority
            Param:
                prev_block - (Block) previous iterating block
                prev_word - (Word) previous iterating word
            '''
            #first and last iterating index before current iterating word in block
            start_word_index = 0
            prev_word_index = int(prev_word.word_id.split('w_')[1])
            #verify not at beginning of block
            if prev_word_index == 0:
                return (None, None) #no previous words to iterate
            else:
                last_word_index = prev_word_index - 1
            
            #iterate from next word until last in current block
            for priority_key, priority in self.priorities.items():
                if priority == False: #skip deselected priorities
                    continue
                for i in range(start_word_index, last_word_index+1):
                    word_id = prev_block.block_id+'w_'+str(i)
                    word_o = prev_block.words[word_id]
                    if word_o.getKeyStatus(priority_key) and not word_o.extracted:
                        prev_block.iterating = True
                        word_o.iterating = True
                        return (prev_block, word_o) #match found
            return (None, None) #no match in current block

        #no data or not word set as iterating
        if not self.block_data or not self.iterating_word:
            return ((None, None), (None, None))

        #store previous starting point and reset iterating block/word
        prev_block, prev_word = self.iterating_block, self.iterating_word
        self.deIterateLast()
   
        #find a match in current block, will lower priority
        found_block, found_word = matchInLatterBlockPortion(prev_block, prev_word)
        if found_block and found_word:
            self.iterating_block = found_block
            self.iterating_word = found_word
            #found_block is same as prev_block
            return ((prev_block, prev_word),(self.iterating_block, self.iterating_word))
            
        #find a match in other blocks, will lower priority
        next_block = prev_block
        while True:
            next_block = self._getNextBlock(next_block, is_add=True)
            if next_block is None: #no block available
                break
                # return ((None, None), (None, None))
            #exit if looped back to last iterating block
            if next_block.block_id == prev_block.block_id:
                break
            #check if a match in next block
            found_block, found_word = self._getIteratingBlockWord(block=next_block)
            if found_block and found_word:
                self.iterating_block = found_block
                self.iterating_word = found_word
                return ((prev_block, prev_word),(self.iterating_block, self.iterating_word))

        found_block, found_word = matchInPreviousBlockPortion(prev_block, prev_word)
        if found_block and found_word:
            self.iterating_block = found_block
            self.iterating_word = found_word
            #found_block is same as prev_block
            return ((prev_block, prev_word),(self.iterating_block, self.iterating_word))

        #no match found after word or before word
        return ((None, None), (None, None))
