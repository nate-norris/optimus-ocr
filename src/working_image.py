
import tkinter as tk

from image_manipulate.invoker import Invoker
from image_manipulate.receiver import ImageManipulateReceiver
from image_manipulate.photo_settings import PhotoSettings
from image_manipulate.files_to_images import FilesToImages

class WorkingImage(object):
    ######################################################
    # store all data associated with the uploaded image
    # Working image contains path to original file, 
    #   objects to perform image altering and its currently altered self
    #   associated to image being OCRd, 
    #   image sizes for proper canvas display/pixel calculation
    ######################################################

    __slots__ = ('index', 'path', 'tiff', 'tiff_adjusted', 'ocr_image', 'thumbnail', 'canvas_image', \
        'canvas_width', 'canvas_height', 'ratio', \
        'invoker', 'image_manipulator', 'photo_settings', \
        'block_data')

    def __init__(self, index, file_path, wand, thumbnail, canvas_w, canvas_h):
        ''' initialize storage of WorkingImage objects 
        Param:
            index - int index of the added image object
            file_path - the converted tiff location
            wand - wand.image.Image as a tiff
            thumbnail = PIL ImageTk.PhotoImage
            canvas_w, canvas_h: canvas width and height for determining display image size
        '''
        self.index = index #index in working images dictionary\
        self.path = file_path #path to image TIFF

        #used images in Working Image object
        self.tiff = wand #main tiff original image for quick resetting
        self.tiff_adjusted = self.tiff.clone()# adjustments made to tiff
        self.ocr_image = None #higher quality PIL image for OCR
        self.thumbnail = thumbnail #PIL ImageTk PhotoImage thumbnail

        # set the display canvas_image
        self.canvas_image = None #tk PhotoImage PPM (GIF,PGM,PPM)
        self.canvas_width, self.canvas_height, self.ratio = \
            self._getCanvasImageDimensions(canvas_w, canvas_h)
        self.setCanvasImage()
        
        # image manipulation commands
        self.invoker = Invoker()
        self.image_manipulator = ImageManipulateReceiver()
        self.photo_settings = PhotoSettings() #settings modified in image manipulator

        #ocr BlockData object of blocks and words
        self.block_data = None

    def _getCanvasImageDimensions(self, c_width, c_height):
        ''' set canvas dimensions for this image
        Param: 
            c_width, c_height: canvas width and height
                for image to occupy
        Return: 
            (tuple) width, height, ratio dimensions
                (int, int, float)
        '''
        #original image width and height
        with self.tiff.clone() as img: #protect original
            width, height = img.width, img.height
            #ratios from canvas to original
            ratio_width, ratio_height = c_width / width, c_height / height
            
            #the ratio used is the lesser of the ratios
            #not the corresponding side
            if ratio_height <= ratio_width:
                canvas_height = c_height # height * ratio_height
                canvas_width = int(ratio_height * width) 
                ratio = ratio_height
            else:
                canvas_width = c_width
                canvas_height = int(ratio_width * height)
                ratio = ratio_width

        return (canvas_width, canvas_height, ratio)

    def setCanvasImage(self) -> None:
        ''' sets an image suitable for display on the GUI based off actual image and desktop dimensions
        will be called whenever a change to the image occurs:
            image creation/ image altering /image resetting
        '''
        self.canvas_image = FilesToImages.wandTiffToTkPPM(\
            self.tiff_adjusted, self.canvas_width, self.canvas_height)

    def assignBlockData(self, block_data):
        ''' new BlockData has been returned for this object
        set the data and allow BlockData to update it's secondary boundaries 
        based off this objets ratio
        Param:
            block_data - BlockData being assigned
        '''
        if not block_data:
            return
        self.block_data = block_data
        self.block_data.updateBoundaries(self.ratio)