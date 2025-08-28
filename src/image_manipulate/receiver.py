from wand.image import Image

class ImageManipulateReceiver(object):
    ######################################################
    # perform various photo manipulations on the current image
    # can be implemented as a Receiver object in command pattern
    ######################################################

    def __init__(self, image=None) -> None:
        ''' 
        Param: 
            image - Wand.image TIFF
        '''
        self._image = image

    @property
    def image(self):
        return self._image
    @image.setter
    def image(self, val):
        self._image = val

    #---------- CONTRAST
    def autoLevelContrast(self) -> None:
        self.image.auto_level()

    def contrastLevel(self, contrast=0) -> None:
        #range -100 to 100
        self.image.brightness_contrast(brightness=0.0, contrast=contrast, channel=None)

    def sigmoidalContrast(self, strength=0, level=0.0):
        #strength 0-20, level 0-1
        midpoint = self.image.quantum_range * level
        sharp = True
        self.image.sigmoidal_contrast(sharpen=sharp, strength=strength, \
            midpoint=midpoint, channel=None)

    #---------- NOISE
    def noiseEnhance(self) -> None:
        self.image.enhance()

    def despeckle(self) -> None:
        self.image.despeckle()

    def blurNoise(self, level=0.0):
        thresh = self.image.quantum_range * level
        self.image.selective_blur(radius=8.0, sigma=3.0, threshold=thresh, channel=None)

    def kuwaharaNoise(self, radius=0):
        #standard sigma = radius - 0.5 so set at .9 of radius
        sigma = radius * 0.9 
        self.image.kuwahara(radius=radius, sigma=sigma)

    def waveletNoise(self, soft=0.0, level=0.0):
        thresh = self.image.quantum_range * level
        self.image.wavelet_denoise(threshold=thresh, softness=soft)

    #---------- COLOR
    def normalizeColors(self) -> None:
        self.image.normalize()

    def blackLevel(self, b=0.0) -> None:
        #0 black is standard to 1 is more black
        self.image.level(black=b, white=1.0, gamma=1.0, channel=None)

    def whiteLevel(self, w=1.0) -> None:
        #1 white is standard to 0 is more white
        self.image.level(black=0.0, white=w, gamma=1.0, channel=None)

    def grayscale(self) -> None:
        self.image.transform_colorspace('gray')

    def gammaAuto(self) -> None:
        self.image.auto_gamma()

    def gammaLevel(self, level=0.0):
        self.image.gamma(level, channel=None)

    def solarLevel(self, level=0.0):
        thresh = self.image.quantum_range * level
        self.image.solarize(threshold=thresh, channel=None) #standard options

    #---------- OTHER 
    def sharpen(self, sigma=0, radius=1.0):
        self.image.adaptive_sharpen(radius=radius, sigma=sigma)

    def brightLevel(self, level=0):
        #range -100 to 100
        self.image.brightness_contrast(brightness=level, contrast=0.0, channel=None)

        




