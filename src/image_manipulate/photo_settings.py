
class PhotoSettings(object):
    ######################################################
    # store default and current photo manipulation settings
    ######################################################

    __slots__ = ('auto_level_contrast', 'contrast', \
        'sigmoid_contrast_strength', 'sigmoid_contrast_level', \
        'noise_enhance', 'despeckle', 'blur_level', 'kuwahara_radius', \
        'wavelet_soft', 'wavelet_level', 'normalize_colors', 'gray', \
        'black_level', 'white_level', 'gamma_auto', 'gamma_level', \
        'solar_level', 'sharp_sigma', 'sharp_radius', 'bright_level')

    def __init__(self) -> None:
        ''' initialize storage of WorkingImage objects 
        Param:
        '''
        
        self.auto_level_contrast = False
        self.contrast = 0 #-100 to 100
        self.sigmoid_contrast_strength = 0 #0 - 20
        self.sigmoid_contrast_level = 0.0 #0.0 -1.0

        self.noise_enhance = False
        self.despeckle = False
        self.blur_level = 0.0
        self.kuwahara_radius = 0 #0-20
        self.wavelet_soft = 0.5
        self.wavelet_level = 0.0
        
        self.normalize_colors = False
        self.gray = False
        self.black_level = 0.0 #0-1
        self.white_level = 1.0 #0-1
        self.gamma_auto = False
        self.gamma_level = 'NA'
        self.solar_level = 0.0 #0-1

        self.sharp_sigma = 0#0-10
        self.sharp_radius = 1.0#0.0-1.0
        self.bright_level = 0 #-100 to 100


    def resetSettings(self) -> None:
        ''' reset all values to what they were when initialized '''
        
        self.auto_level_contrast = False
        self.contrast = 0 #-100 to 100
        self.sigmoid_contrast_strength = 0 #0 - 20
        self.sigmoid_contrast_level = 0.0 #0.0 -1.0

        self.noise_enhance = False
        self.despeckle = False
        self.blur_level = 0.0
        self.kuwahara_radius = 0 #0-20
        self.wavelet_soft = 0.5
        self.wavelet_level = 0.0
        
        self.normalize_colors = False
        self.gray = False
        self.black_level = 0.0 #0-1
        self.white_level = 1.0 #0-1
        self.gamma_auto = False
        self.gamma_level = 'NA'
        self.solar_level = 0.0 #0-1

        self.sharp_sigma = 0#0-10
        self.sharp_radius = 1.0#0.0-1.0
        self.bright_level = 0 #-100 to 100

    def __repr__(self):
        string = ''
        string += 'CONTRAST: '+str(self.auto_level_contrast)+', '+ \
            str(self.contrast)+', '+str(self.sigmoid_contrast_strength)+', '+\
            str(self.sigmoid_contrast_level)+'\n'
        string += 'NOISE: '+str(self.noise_enhance)+', '+ \
            str(self.despeckle)+', '+str(self.blur_level)+', '+\
            str(self.kuwahara_radius)+', '+str(self.wavelet_soft)+', '+str(self.wavelet_level)+'\n'
        string += 'COLORS: '+str(self.normalize_colors)+', '+ \
            str(self.gray)+', '+str(self.black_level)+', '+\
            str(self.white_level)+', '+str(self.gamma_auto)+', '+str(self.gamma_level)+\
            ', '+str(self.solar_level)+'\n'
        string += 'OTHER: '+str(self.sharp_sigma)+', '+str(self.sharp_radius)+ \
            ', '+str(self.bright_level)+'\n'

        return string


