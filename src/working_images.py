from working_image import WorkingImage

class WorkingImages(object):
    ######################################################
    # store WorkingImage objects and access to them
    ######################################################
    __slots__ = ('working_images', '_last_index')

    def __init__(self):
        ''' initialize storage of WorkingImage objects '''
        self.working_images = dict() #cannot be list as deletion will ruin the index
        self._last_index = 0 #first entry will be 1

    def insertWorkingImage(self, path, wand, thumbnail, \
        canvas_w, canvas_h):
        ''' creates new WorkingImage object and adds to working_images
        Param:
            path - path to the tiff image
            tiff - converted tiff image
        Return: WorkingImage created
        '''
        self._last_index += 1 #update index
        #create working image object
        wi = WorkingImage(self._last_index, path, \
            wand, thumbnail, canvas_w, canvas_h)

        #assign to working_images dict
        self.working_images[self._last_index] = wi
        #return WorkingImage object
        return wi

    def getWorkingImage(self, index):
        ''' returns WorkingImage object at index
        Param:
            index (string) - integer string from button text
        Return: WorkingImage object
        '''
        index = int(index) #convert as button text is identifier
        return self.working_images[index]

    def removeWorkingImage(self, index):
        ''' delete WorkingImage object from dict
        no need to change working_images index or _last_index
        Param: index (string) to be removed
        '''
        del self.working_images[index] #remove WorkingImage