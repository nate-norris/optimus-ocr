from collections import OrderedDict

class LoggedWord(object):
    ######################################################
    # 
    ######################################################

    __slots__ = ('x1', 'y1', 'x2', 'y2', 'row', 'column', 'is_bound')

    def __init__(self, x1, y1, x2, y2, row, column) -> None:
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.row = row
        self.column = column
        self.is_bound = False

    def getBoundaries(self):
        return (self.x1, self.y1, self.x2, self.y2)

class LoggedBlock(object):

    __slots__ = ('block_id', 'x1', 'y1', 'x2', 'y2')

    def __init__(self, block_id, x1, y1, x2, y2) -> None:
        self.block_id = block_id
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2

class LoggedPage(object):

    __slots__ = ('page_id', 'name', '_words', '_blocks')

    def __init__(self, page_id, name) -> None:
        self.page_id = page_id
        self.name = name
        self._words = list()
        self._blocks = OrderedDict()

    @property
    def words(self):
        return self._words
    def addWord(self, x1, y1, x2, y2, row, column):
        self._words.append(LoggedWord(x1, y1, x2, y2, row, column))

    @property
    def blocks(self):
        return self._blocks
    def addBlock(self, block_id, x1, y1, x2, y2):
        self._blocks[block_id] = LoggedBlock(block_id, x1, y1, x2, y2)

class LoggedExtraction(object):
    __slots__ = ('name', 'description', '_pages')

    def __init__(self, name, desc) -> None:
        self.name = name
        self.description = desc
        #key page id, value logged page
        self._pages = dict()

    @property
    def pages(self):
        return self._pages
    def addPage(self, page_id, name):
        self._pages[page_id] = LoggedPage(page_id, name)

    def getLoggedPage(self, page_id):
        for p_id, logged_page in self._pages.items():
            if p_id == page_id:
                return logged_page

class LoggedTable(object):

    __slots__ = ('table_id', 'name', 'description', '_extractions')

    def __init__(self, t_id, db) -> None:
        self.table_id = t_id
        self.name = None
        self.description = None
        # key: extraction id, value logged extraction
        self._extractions = dict()
        self._createExtractedObjects(db)

    @property
    def extractions(self) -> dict:
        return self._extractions
    def addExtraction(self, e_id, name, desc) -> None:
        self._extractions[e_id] = LoggedExtraction(name, desc)

    def _createExtractedObjects(self, db) -> None:
        self.name, self.description = db.getTableInfo(self.table_id)

        extractions = db.getTableExtractionInfo(self.table_id)
        for extraction in extractions:
            
            #add extraction
            e_id = extraction[0]
            self.addExtraction(e_id, extraction[1], extraction[2]) # id, name, description

            #add pages
            pages = db.getExtractionPageInfo(e_id)
            for page in pages:
                p_id = page[0]
                self._extractions[e_id].addPage(p_id, page[1])

                # add block recognition
                block_dict = db.getExtractionPageBlockData(p_id)
                for block_id, points in block_dict.items():
                    self._extractions[e_id].pages[p_id] \
                        .addBlock(block_id, points[0], points[1], points[2], points[3])
                # add words
                words = db.getPageExtractedWords(p_id)
                for word_v in words:
                    self._extractions[e_id].pages[p_id] \
                        .addWord(word_v[0], word_v[1], word_v[2], word_v[3], word_v[4], word_v[5])

    def getExtractionsWithLoggedWords(self):
        ''' all extractions with logged words 
        Returns:
            (dict)
        '''
        extractions_with_words = dict()
        for e_id, e in self._extractions.items():
            for _, p in e.pages.items():
                if len(p.words) > 0:
                    extractions_with_words[e_id] = e

        return extractions_with_words
