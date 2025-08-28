from tkinter.filedialog import askopenfilenames #select images
from tkinter import messagebox as tkMessageBox
import re

from working_images import WorkingImages
from database import OptimusDB
# from ocr.optimus_ocr import OptimusOCR
from image_manipulate.files_to_images import FilesToImages
from modals.run_extraction_modal import RunExtractionModal

class GuiLogic(object):
    ######################################################
    # contains access to all builders and their methods
    # stores WorkingImages for program execution
    # commonly used when needing to execute similar logic on multiple builders
    ######################################################

    def __init__(self, root):
        ''' setup for outer gui
        Param: 
            title - title string
            rows - row sizes list
            columns - column sizes list
        '''
        self.root = root #toplevel root
        self.builders = dict() #reference builders by name
        self.images = WorkingImages()
        self.wi = None
        self.fti = FilesToImages()

        self.db = OptimusDB()
        self.optimus_menu = None
    
    def clearMemory(self):
        del self.builders
        del self.wi
        del self.images
        del self.fti
        self.db.closeConnection()

    def registerBuilder(self, builder):
        ''' register builders to class
        Param: builder (AbsFrameBuilder) object
        '''
        #assign to dict by builder frame name
        self.builders[builder.frame.winfo_name()] = builder

    #file uploads ---------------------------------------------------------------------------
    def uploadFiles(self, event):
        ''' add image objects from user selection 
        Param: <Button-1> left click button event
        Return: 'break' to reset event click
        '''

        def notifyUploadFailures(not_covered, failures):
            ''' shows message box of failed uploads
            Param:
                not_covered - (list) of directories with not supported file types
                failures - (list) failed directories that are supported
            '''
            error_message = ''
            # unsupported file extensions
            if not_covered:
                error_message += 'UNSUPPORTED UPLOADS \n'
                for f in not_covered:
                    error_message += f + '\n'
                error_message += '\n'
            #failed uploads
            if failures:
                error_message += 'FAILED UPLOADS \n'
                for f in failures:
                    error_message += f + '\n'

            if error_message: #not empty
                tkMessageBox.showerror(title="UPLOAD ERROR", message=error_message)
                
        builder = self.builders['upload_files']

        #open window to select files
        files = askopenfilenames(parent=self.root, title='Select files for OCR.') #return tuple of files
        not_covered = FilesToImages.checkNotSupportedFiles(files) #unsupported file types
        covered = [x for x in files if x not in not_covered] #supported file types
            
        #converts upload to tiff and saves in output folder
        tiff_dict = self.fti.convertFiles(covered)
        failed = list() # covered file formats but failed tiff conversion
        for file_path, tiff_paths in tiff_dict.items():
            if tiff_paths[0] != None:
                for tiff_path in tiff_paths:
                    
                    #tiff Wand image original
                    wand = FilesToImages.fileToWand(tiff_path)
                    #thumbnail
                    thumbnail = FilesToImages.wandTiffToTkPPMThumbnail(wand, \
                        builder.scroller.canvas.winfo_width())
                    wi = self.images.insertWorkingImage(\
                        tiff_path, wand, thumbnail, \
                        self.builders['image'].canvas.winfo_width(), \
                        self.builders['image'].canvas.winfo_height())

                    builder.insertImageThumbnail(wi.index, wi.thumbnail)
                    self.optimus_menu.addOCRSelection(wi.index)
            else:
                failed.append(file_path) #fti returned None
        
        notifyUploadFailures(not_covered, failed)
        self.builders['alter_image'].updateMenus()
        return 'break' #reset event click

    def deleteUploadLogic(self):
        ''' deletes uploaded image and removes all associated objects
        called from "upload_files" builder,
        requires:"upload_files" and "image" builder, and WorkingImages
        ''' 
        #unpacks from scrollbar and refreshes scrollbar
        builder = self.builders['upload_files']
        id_image, selected_deleted = builder.deleteUpload() #last right selected deleted

        #clear image canvas and stop image manipulation
        #if the selected image was deleted
        if selected_deleted:
            self.wi = None
            self.builders['image'].clearCanvas()
            self.builders['notebook'].enableNotebook(is_alter=True, is_ocr=True, enabled=False)
            # reset iterator
            self.builders['ocr_main'].iterator.clearIterator()
            self.builders['ocr_main'].setLastWordText('')
            self.builders['ocr_main'].setIteratingWordText('')
            #turn off selector if selected
            self.optimus_menu.wordSelectorOn()

        self.images.removeWorkingImage(id_image) #remove image from working images
        self.optimus_menu.deleteOCRSelection(id_image) #remove from menu selection
        self.builders['alter_image'].updateMenus() #get rid of deleted page in modifying image

    def uploadSelected(self, id_image):
        ''' display selected image on main view
        Param: id_image - (int) image id
        '''
        def resetLastSelectedWorkingImage():
            if not self.wi:
                return

            ocr_b = self.builders['ocr_main']
            iterating_word = ocr_b.iterating_word #get the iterating word
            if iterating_word:
                iterating_word.iterating = False # set it to no longer iterating
                ocr_b.setIteratingWordText('') # wipe GUI of iterating text
            
            #reset last Word and boundary boxes, alters GUI text
            self.builders['image'].swapLastWordSelected() 
            

        #set current working image
        wi = self.images.getWorkingImage(id_image)
        if wi is self.wi:
            return
        resetLastSelectedWorkingImage()
        self.wi = wi

        #previous area selector settings
        is_area_selector_on = self.optimus_menu.word_selector.get()

        #show image on canvas
        self.builders['image'].displayUpload(self.wi, is_area_selector_on)
        # self.builders['image'].hideUnhideRectangles() # display current priorities
        #enable notebook widgets
        self.builders['notebook'].enableNotebook(is_alter=True, is_ocr=True, enabled=True)

        #notify notebook frames of new image
        self.builders['alter_image'].wi = self.wi
        #update gui with current photo settings for wi
        self.builders['alter_image'].updateAlterSettingsGui()
        # update in case previously disabled
        self.builders['alter_image'].updateMenus() 

        #notify block/word priorities
        self.optimus_menu.updateRectanglePriority()
        # notify iterator of data handling
        self.builders['ocr_main'].iterator.newData(self.wi.block_data)
        # match regular expressions
        self.builders['ocr_main'].updateColumnRegs()
        # notify extractor
        self.builders['ocr_main'].updateImageLogInfo(self.wi.index, self.wi.block_data)
        

    #Photo manipulation ---------------------------------------------------------------------------
    def resetPhotoImage(self):
        #clear command history
        self.wi.invoker.clearHistory()
        #reinitialize photo settings
        self.wi.photo_settings.resetSettings()
        #update gui with current photo settings for wi
        self.builders['alter_image'].updateAlterSettingsGui()

        #display original image
        self.wi.tiff_adjusted = self.wi.tiff.clone()#reset tiff
        self.wi.setCanvasImage()#create PIL
        #show image on canvas
        is_area_selector_on = self.optimus_menu.word_selector.get()
        self.builders['image'].displayUpload(self.wi, is_area_selector_on)

    def modifyPhotoImage(self): 

        #modify the image in manipulator
        self.wi.image_manipulator.image = self.wi.tiff.clone() #modify new copy
        self.wi.invoker.executeCommands()

        #set modified image to working image
        self.wi.tiff_adjusted = self.wi.image_manipulator.image
        self.wi.setCanvasImage()
        #show image on canvas
        is_area_selector_on = self.optimus_menu.word_selector.get()
        self.builders['image'].displayUpload(self.wi, is_area_selector_on)

    #OCR ---------------------------------------------------------------------------

    def _performOCR(self, pil_image):
        ''' executes OCR on image returns block data 
        Param: 
            pil-image (PIL Image TIFF)
        Returns 
            BlockData object if data exists
            None if no data
        ''' 
        block_data = OptimusOCR().getImageData(pil_image)
        return block_data

    def ocrWorkingImage(self, id_image):
        ''' ocr a single image by id and update the images data
        Param:
            id_image - WorkingImage.index 
        '''

        wi = self.images.getWorkingImage(id_image)
        wi.ocr_image = FilesToImages.wandTiffToPilTiff(wi.tiff_adjusted)
        # data = self.builders['ocr_main'].performOCR(wi.ocr_image)
        data = self._performOCR(wi.ocr_image)
        wi.assignBlockData(data)

        # call additional updates if ocr for current image
        if self.wi:
            if self.wi.index == id_image:
                self._notifyOCR()
        
    def ocrCurrentWorkingImage(self):
        ''' ocr the currently selected image and update 
        the image canvas with current block data
        '''
        if self.wi is None:
            return #no current image selected

        #ocr the working image
        self.ocrWorkingImage(self.wi.index)
        self._notifyOCR()

    def _notifyOCR(self):
        #notify iterator of changed data if for selected working image
        self.builders['ocr_main'].iterator.newData(self.wi.block_data)
        #no last selected word
        self.builders['ocr_main'].setLastWordText('')
        #match regular expressions for column
        self.builders['ocr_main'].updateColumnRegs()
        # update image logging info after ocr
        self.builders['ocr_main'].updateImageLogInfo(self.wi.index, self.wi.block_data)
        #display boxes on image canvas
        self.builders['image'].createRectangles(wi=self.wi)

    #ITERATING ------------------------------------------------------------------------

    def matchRegularExpressions(self, regexes):
        ''' ocr a single image by id and update the images data
        Param:
            id_image - WorkingImage.index 
        '''
        

        if not self.wi:
            return #must have WorkingImage set
        elif not self.wi.block_data:
            return #block data wont exist if no ocr'd data
        elif len(regexes) == 0:
            return #no regular expressions to match

        for _, block_o in self.wi.block_data.data.items():
            for _, word_o in block_o.words.items():
                # Word does or does not match column datatype
                word_o.column_match = GuiLogic.matchText(word_o.text, regexes)

        self.builders['image'].hideUnhideRectangles()

    @staticmethod
    def matchText(word_text, regexes):
        for regex in regexes:
            if re.fullmatch(regex, word_text):
                return True
        return False 
    
    # TABLE -------------------------------------------------------------------
    
    def newTable(self, table_name, description, column_to_datatpe):
        ''' a new table has been added
        Param:
            table_name - (str) unique table name
            description - (str) table description
            column_to_datatype 
        '''
        self.db.newTable(table_name, description, column_to_datatpe)
        #display on gui
        self.builders['ocr_main'].initializeTable(table_name)
        self.optimus_menu.addTableSelection(table_name)

    # EXTRACTION METHODOLOGY -----------------------------------------------

    def newExtraction(self, name, description, pages, table, table_id) -> None:
        '''
        a new extraction has been created, notify all required objects
        Param:
            name - (str) name of extraction
            description - (str) description of extraction
            pages - (list) of (str) page names for extraction
            table - (str) unique table name
            table_id - (int) id of table extraction is assigned to
        '''

        self.db.newExtraction(name, description, table_id, pages)
        # self.optimus_menu.addExtractionSelection(name, table, table_id, description, pages)
        self.optimus_menu.updateModifyExtractions()
        self.builders['ocr_main'].updateExtractionOptions()

    def updateExtractions(self, extraction_name, added_extraction_pages, \
        deleted_extraction_pages, cleared_extraction_pages) -> None:
        ''' apply all updates required to an extraction, notify all required objects 
        Param:
            extraction_name - (str) unique extraction name
            added_extraction_pages - (list) of (str) new page additions to an extraction by name
            deleted_extraction_pages - (list) of (str) removed pages from an extraction by name
            cleared_extraction_pages - (list) of (str) remove the containing word boundaries by name
        '''
        
        #update database
        extraction_id = self.db.getExtractionID(extraction_name)
        #add new pages
        for page_name in added_extraction_pages:
            self.db.insertExtractionPage(page_name, extraction_id)
        #delete removed pages
        for page_name in deleted_extraction_pages:
            page_id = self.db.getExtractionPageIDByID(extraction_id, page_name)
            self.db.deleteExtractionPage(page_id)
        #clear boundary words
        for page_name in cleared_extraction_pages:
            page_id = self.db.getExtractionPageIDByID(extraction_id, page_name)
            #remove all word boundaries
            self.db.clearExtractionPageBlocks(page_id)
            #remove image recognition
            self.db.deletePageBoundaries(page_id=page_id)
            #delete image thumbnail for page id
            
            self.builders['ocr_main'].pageHasBeenCleared(page_id)

        self.optimus_menu.updateModifyExtractions()
        self.builders['ocr_main'].updateExtractionOptions()

    def deleteExtraction(self, extraction_name):
        ''' delete an extraction, notify all required objects 
        Param:
            extraction_name - (str) unique extraction name
        '''
        extraction_id = self.db.getExtractionID(extraction_name)
        self.db.deleteTableExtraction(extraction_id)

        self.optimus_menu.updateModifyExtractions()
        self.builders['ocr_main'].updateExtractionOptions()

    def autoRunExtractionMethod(self, extraction_id, logged_extraction, upload_to_page, enforced_columns):
        ''' run extraction methods on current table, 
        all uploads performing extraction will be OCRd
        a table will already be selected and existing in builder ocr main
        Param:
            extraction_id - (int)
            logged_extraction - (extraction_logging.logged.LoggedExtraction)
                contains boundary pixels
            upload_to_page - (collections.OrderedDict)
                key: upload id, value: page id
            enforced_columns - (dict)
                key: column id, value: bool
        '''

        # save previous selections ------------------------------
        current_wi_id = self.wi.index if self.wi else None # previous working image id
        # previous iterate priorities
        view_options = dict() #store previous
        options = ['last', 'column', 'selected', 'deselected', 'extracted', 'block']
        for option in options:
            view_options[option] = self.optimus_menu.view_options[option][0].get()
            self.optimus_menu.view_options[option][0].set(False)
        self.optimus_menu.updateRectanglePriority()

        #clear last iteration
        b = self.builders['ocr_main'].iterator.iterating_block
        w = self.builders['ocr_main'].iterator.iterating_word
        self.builders['ocr_main'].iterator.deIterateLast() #reset settings for iteration
        self.builders['image'].setIteratingBlockWord(b, w, None, None)

        w = self.builders['ocr_main'].width
        h = self.builders['ocr_main'].header_height - 10 #account for menu
        x = self.root.winfo_screenwidth() - w - 20
        y = 70
        geo_string = str(w)+'x'+str(h)+'+'+str(x)+'+'+str(y)
        RunExtractionModal(self.root, view_options, current_wi_id, geo_string, self, \
            logged_extraction, self.builders['ocr_main'].table, upload_to_page, enforced_columns)
