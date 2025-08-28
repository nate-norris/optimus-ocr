import os #file extensions
import locale #pdf encodings
import io #bytes images
# PIL.ImageTk.PhotoImage(png)
from wand.image import Image as WandImage
import PIL
from tkinter import PhotoImage as TkPhotoImage
import ghostscript._gsprint as gs
from PyPDF2 import PdfFileReader

class FilesToImages(object):
    ######################################################
    #
    # convert various file formats
    # primary supports images using imagemagick, ghostscript and PIL
    # uses temporary directories for image altering between library types
    #
    ######################################################

    # base directory for manipulation
    MANIPULATE_PATH = os.getcwd() + '\\image_manipulate\\'
    #approved file formats for image conversion
    APPROVED_IMAGE = ['.jpeg', '.jpg', '.png', '.tiff', '.bmp', '.jbig']
    APPROVED_WORD = ['.doc', '.docx']
    APPROVED_OTHER = ['.pdf', '.txt']

    def __init__(self, master=None):
        self.count = 0 #image naming convention
    
    @staticmethod
    def clearOutputDirectory() -> None:
        ''' clear all tiff images in ouput file
            clear all temp files in temp_image file
        '''
        # clear original tiff images
        outfile = FilesToImages.MANIPULATE_PATH+'\\output\\'
        filelist = [f for f in os.listdir(outfile) if f.endswith('.tiff') ]
        for tiff_file in filelist:
            image_file = os.path.join(outfile, tiff_file)
            os.remove(image_file)
        
        # clear temp images
        outfile = FilesToImages.MANIPULATE_PATH+'\\temp_image\\'
        for tiff_or_ppm in os.listdir(outfile):
            image_file = os.path.join(outfile, tiff_or_ppm)
            os.remove(image_file)


    #---- conversion of file uploads to images ----------------------------------------------
    #----------------------------------------------------------------------------------------
    @staticmethod
    def checkNotSupportedFiles(files):
        ''' determines which uploads are not supported
        Param: files - directory extensions of all uploaded files
        Returns:
            bad_uploads (list) - not supported extensions
        '''
        bad_uploads = set() #bad extensions uploaded
        for file_path in files:
            #lower case of file extension
            ext = os.path.splitext(file_path)[1].lower() 

            if not (ext in FilesToImages.APPROVED_IMAGE + \
                FilesToImages.APPROVED_WORD + FilesToImages.APPROVED_OTHER): #extension not covered
                bad_uploads.add(file_path) #add to notify user
        return bad_uploads

    def convertFiles(self, file_paths):
        ''' convert all uploads to a high quality tiff image and notify caller of the saved tiff location(s)
        Param: file_paths - string of uploaded file paths
        Returns: 
                dictionary w/ key = file_path
                values = tuple of tiff file locations for each associated upload
        '''
        #file path to tiff file(s) being added
        current_dict = dict() 
        for file_path in file_paths:

            ext = os.path.splitext(file_path)[1].lower() #file extension type
        
            if ext in FilesToImages.APPROVED_IMAGE: #standard image
                tiff = self._convertImage(file_path) #saved image path
                tiff_paths = (tiff,) #can wrap (None, )
            elif ext == FilesToImages.APPROVED_OTHER[0]: #pdf
                # paths for each pdf image
                tiff_paths = self._convertPdf(file_path) 
                if tiff_paths is None:
                    tiff_paths = (None,)
            elif ext == FilesToImages.APPROVED_OTHER[1]: #txt upload
                #TODO not implemented yet
                tiff_paths = (None,)
            elif ext in FilesToImages.APPROVED_WORD: #word doc
                #TODO not implemented yet
                tiff_paths = (None,)

            #assign current upload to tiff file location(s) in output
            current_dict[file_path] = tiff_paths #tuple
        return current_dict

    #HELPER METHODS FOR CONVERSION ----
    def _convertImage(self, file_path):
        ''' standard image files 
        Param: file_path: full file extension string
        Returns:
            list file tiff paths on success
            None on failure
        '''
        outfile = FilesToImages.MANIPULATE_PATH+'\\output\\'
        self.count += 1
        try:
            with WandImage(filename=file_path) as original:
                image = original.convert('tiff') #convert tiff
                #save next image file
                count = '{:03d}'.format(self.count)
                name = outfile+count+'.tiff'
                image.save(filename=name)
                return name
        except Exception:
            return None #failed to create tiff

    def _convertPdf(self, file_path):
        ''' standard image files 
        Param: file_path: full file extension string
        Returns:
            list file tiff paths on success
            None on failure
        '''

        outfile = FilesToImages.MANIPULATE_PATH+'\\output\\'
        self.count += 1
        base_name = outfile+str(self.count)+'_'
        
        args = [
            'pef2jpeg',
            '-dBATCH',
            '-dNOPAUSE',
            '-dQUIET',
            '-r300',
            # '-sPDFPassword='+password, #password='somepassword'
            '-sDEVICE=tiff48nc',
            '-sOutputFile='+base_name+'%03d.tiff',
            file_path
        ]
        try:
            encoding = locale.getpreferredencoding()
            args = [a.encode(encoding) for a in args]

            instance = gs.new_instance()
            gs.init_with_args(instance, args)
            gs.delete_instance(instance)

            #create pdf file name reference
            pages = PdfFileReader(file_path).getNumPages()
            names = list()
            for i in range(1, pages+1):
                count = '{:03d}'.format(i)
                names.append(base_name+count+'.tiff')
            return names
            
        except Exception:
            return None #not tuple

    def _convertWord(self, file_path):
        pass

    def _convertTxt(self, file_path):
        pass
            
  
    #---- conversion of file uploads to images ----------------------------------------------
    #----------------------------------------------------------------------------------------
    @staticmethod
    def fileToWand(tiff_file):
        return WandImage(filename=tiff_file)

    @staticmethod
    def wandTiffToTkPPM(wand_tiff, width, height):
        ''' convert a Wand Tiff image to a tkinter PPM Image 
        Param: 
            wand_tiff - Wand TIFF image
            width - image width to be adjusted to
            height - image height to be adjusted to
        Returns: tkinter PPM image
        '''
        # path = FilesToImages.MANIPULATE_PATH+'\\temp_image\\temp.ppm'
        path = FilesToImages.MANIPULATE_PATH+'\\temp_image\\temp.png'
        with wand_tiff.clone() as adjusting:
            adjusting.resize(width, height, 'lanczossharp')
            # adjusting.convert('ppm')
            adjusting.convert('png')
            adjusting.save(filename=path)
        
        # read the saved ppm as tk photoimage
        return TkPhotoImage(file=path)
    
    @staticmethod
    def wandTiffToTkPPMThumbnail(wand_tiff, width, offset=20):
        ''' convert a Wand Tiff image to a tkinter PPM Image 
        Param: 
            wand_tiff - Wand TIFF image
            width - image width to be adjusted to
            height - image height to be adjusted to
        Returns: tkinter PPM image
        '''
        # path = FilesToImages.MANIPULATE_PATH+'\\temp_image\\temp.ppm'
        path = FilesToImages.MANIPULATE_PATH+'\\temp_image\\temp.png'
        with wand_tiff.clone() as adjusting:
            size = width - offset
            adjusting.thumbnail(size, size)
            # adjusting.convert('ppm')
            adjusting.convert('png')
            adjusting.save(filename=path)
        
        # read the saved ppm as tk photoimage
        # return TkPhotoImage(file=path)

        pil = PIL.Image.open(path, mode='r')
        photo = PIL.ImageTk.PhotoImage(pil)

        return photo

    @staticmethod
    def wandTiffToPilTiff(wand_tiff):
        path = FilesToImages.MANIPULATE_PATH + '\\temp_image\\' + 'temp.tiff'
        wand_tiff.save(filename=path)
        image = PIL.Image.open(path, mode='r')
        
        return image