import abc

class Command(object):
    ######################################################
    #
    # abstract command class
    # wraps a class around method execution
    # implement the receiver object _obj to call appropriate methods
    # each class implementation of Command has its
    #       own implementation of execute method
    #
    ######################################################
    __metaclass__ = abc.ABCMeta

    def __init__(self, obj) -> None:
        self._obj = obj #aggregate receiver object

    @abc.abstractmethod
    def execute(self, *args):
        ''' command to alter receiver object 
        Param:
            *args - unique arguments
                depends on class execute method implemented
        '''
        pass
    
#---------- CONTRAST
class AutoLevelContrastCommand(Command):
    def execute(self, *args) -> None:
        self._obj.autoLevelContrast()
class ContrastLevelCommand(Command):
    def execute(self, *args) -> None:
        contrast = args[0]
        self._obj.contrastLevel(contrast=contrast)
class SigmoidalContrastCommand(Command):
    def execute(self, *args) -> None:
        strength = args[0]
        level = args[1]
        self._obj.sigmoidalContrast(strength=strength, level=level)

#---------- NOISE
class NoiseEnhanceCommand(Command):
    def execute(self, *args) -> None:
        self._obj.noiseEnhance()
class DespeckleCommand(Command):
    def execute(self, *args) -> None:
        self._obj.despeckle()
class BlurNoiseCommand(Command):
    def execute(self, *args) -> None:
        level = args[0]
        self._obj.blurNoise(level=level)
class KuwaharaNoiseCommand(Command):
    def execute(self, *args) -> None:
        radius = args[0]
        self._obj.kuwaharaNoise(radius=radius)
class WaveletNoiseCommand(Command):
    def execute(self, *args) -> None:
        soft = args[0]
        level = args[1]
        self._obj.waveletNoise(soft=soft, level=level)

#---------- COLOR
class NormalizeColorsCommand(Command):
    def execute(self, *args) -> None:
        self._obj.normalizeColors()
class GrayscaleCommand(Command):
    def execute(self, *args) -> None:
        self._obj.grayscale()
class BlackLevelCommand(Command):
    def execute(self, *args) -> None:
        black = args[0]
        self._obj.blackLevel(b=black)
class WhiteLevelCommand(Command):
    def execute(self, *args) -> None:
        white = args[0]
        self._obj.whiteLevel(w=white)
class GammaAutoCommand(Command):
    def execute(self, *args) -> None:
        self._obj.gammaAuto()
class GammaLevelCommand(Command):
    def execute(self, *args) -> None:
        level = args[0]
        self._obj.gammaLevel(level=level)
class SolarLevelCommand(Command):
    def execute(self, *args) -> None:
        level = args[0]
        self._obj.solarLevel(level=level)

#---------- OTHER        
class SharpenCommand(Command):
    def execute(self, *args) -> None:
        sigma = args[0]
        radius = args[1]
        self._obj.sharpen(sigma=sigma, radius=radius)
class BrightLevelCommand(Command):
    def execute(self, *args) -> None:
        level = args[0]
        self._obj.brightLevel(level=level)
