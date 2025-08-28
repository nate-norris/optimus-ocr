import os
import PIL
from wand.image import Image as WandImage

from image_manipulate.files_to_images import FilesToImages

class BlockDataLogger(object):
    ######################################################
    # track pixel information for Block/Word objects
    # recognize differences in image uploads at Block level
    # recognize matches in words at Word level
    # uses database access to Optimus.db
    ######################################################
    IDENTIFIER_PATH = os.getcwd() + '\\extraction_logging\\recognized_pages\\'
    BLOCK_TOLERANCE = 5 #pixel tolerance +- for blocks
    WORD_TOLERANCE = 2 #pixel tolerance +- for words

    def __init__(self, db=None):
        '''
        Param:
            database - (Optimus.db) database access for boundary pixel logging
        '''
        if db:
            self.db = db
        else:
            from database import OptimusDB
            self.db = OptimusDB()

    def logWordBoundaries(self, page_id, box, row_inserted, column_id):
        ''' log word boundaries for a specific page
        Param:
            page_id - (int) page id
            box - (tuple) of x1, y1, x2, y2 for Word boundary box
            row_inserted - (int) of GUI insertion (not dataframe)
            column_id - (int) column id
        ''' 
        x1, y1, x2, y2 = box # word boundary box
        self.db.insertExtractionPageBoundaries(x1, y1, x2, y2, \
            row_inserted, column_id, page_id)

    def logBlocksBoundaries(self, page_id, blocks):
        ''' log block boundary pixels for a given page document
        Param:
            page_id - (int) page id
            blocks - (dict)
                key: block_id (str)
                value: block_data.Block
        '''
        for block_id, block_o in blocks.items():
            x1, y1, x2, y2 = block_o.box
            self.db.insertExtractionPageBlock(page_id, block_id, x1, y1, x2, y2)

    def logPageImage(self, page_id, wand):
        ''' save tiff reference for the data that has last been accepted for a given page
        image will be stored to logger path
        Param:
            page_id - (int) unique page in extraction
            wand - (Wand.image.Image) as tiff
        '''
        # keep as tiff for easy thumbnail conversion
        path = BlockDataLogger.IDENTIFIER_PATH + str(page_id) + '.tiff'
        BlockDataLogger._deletePageImage(page_id)
        with wand as original_tiff:
            original_tiff.save(filename=path)

    def getPageImage(self, page_id, thumb_width):
        ''' get the last referenced thumbnail for a page
        Param:
            page_id - (int) extraction page id
            thumb_width - (int) based off current canvas width for thumbnails
        Returns:
            (PIL.ImageTk.PhotoImage) or (None)
        '''

        path = BlockDataLogger.IDENTIFIER_PATH + str(page_id) + '.tiff'
        try:
            wand = WandImage(filename=path) #determine exception
            thumb = FilesToImages.wandTiffToTkPPMThumbnail(wand, thumb_width)
            return thumb
        except Exception: #wand.exceptions.BlobError no need to import for this
            return None

    @staticmethod
    def _deletePageImage(page_id):
        ''' remove image thumbnail associated to page id if it exists
        Param:
            page_id - (int) each page can only store one page id for image recognition
        '''
        page_image_name = str(page_id) + '.tiff'
        path = BlockDataLogger.IDENTIFIER_PATH + page_image_name
        # delete previous photo id image
        for png_file in os.listdir(BlockDataLogger.IDENTIFIER_PATH):
            if png_file == page_image_name:
                os.remove(path)
                return #only one possible page id
    
    def pageHasBeenLogged(self, page_id):
        ''' check if the current page has had prior loggings
        Param:lot 
            page_id - (int) page id
        Returns: (Boolean)
            True if page already logged, False otherwise
        '''
        prev_page_block_boundaries = self.db.getExtractionPageBlockData(page_id)
        return len(prev_page_block_boundaries) > 0

    def swapBlockBoundaries(self, page_id, blocks):
        ''' clear all previous block boundaries and insert new ones
        Param:
            page_id - (int) pad id
            blocks - (collections.OrderedDict) of all blocks in image
                key: block_id (str)
                value: (block_data.Block)
        '''
        self.db.clearExtractionPageBlocks(page_id)
        self.logBlocksBoundaries(page_id, blocks)

    def isPageMatchingBlocks(self, page_id, blocks):
        ''' determine reasonable image match for a logged page based off Block locations
        Param:
            page_id - (int) page id
            blocks - (collections.OrderedDict) of all blocks in image
                key: block_id (str)
                value: (block_data.Block)
        Returns: (Boolean)
            True if page seems to match, False otherwise
        '''

        # previously set boundaries for page
        block_boundaries = self.db.getExtractionPageBlockData(page_id)

        #compare ordered dict keys and dict keys
        if list(blocks.keys()) != list(block_boundaries.keys()):
            return False #blocks are added or missing

        tol = BlockDataLogger.BLOCK_TOLERANCE
        for block_id, block_o in blocks.items(): #block object in current ocrd blocks

            # each logged point (x1,y1,x2,y2) in Block
            for index, point in enumerate(block_boundaries[block_id]):
                high, low = point + tol, point - tol #create tolerances
                #verify not outside tolerance for all points
                if block_o.box[index] > high or block_o.box[index] < low:
                    return False #outside of block boundaries

        return True #good match


