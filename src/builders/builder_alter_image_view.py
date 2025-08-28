import tkinter as tk
from tkinter import ttk as ttk
from functools import partial

from builders.builder_abstract import AbsFrameBuilder
import image_manipulate.commands as photo_commands

class AlterImageViewBuilder(AbsFrameBuilder):
    ######################################################
    #
    # builder pattern implemented for tab inside NotebookViewBuilder 
    # modifies image settings
    # contains basic photo manipulation for...
    #   color, contrast, sharpness, denoise, and brightness
    #
    ######################################################

    def frameSetup(self, root, screen_height, screen_width, row_weightings, col_weightings):
        self.root = root #notebook parent
        #placeholder for current working image object passed by aggregation
        self.wi = None 
        
    def addFrame(self, name):
        self.frame = ttk.Frame(self.root, name=name)
        self.frame.pack_propagate(False) #stop widgets from resizing the frame

    def frameLayout(self):
        
        #CONTRAST-------------------------------------
        #frame setup
        frame_contrast = ttk.Frame(self.frame)
        frame_contrast.pack(expand=True, fill=tk.X, padx=10, pady=10, side=tk.TOP)
        for i in range(3):
            frame_contrast.grid_rowconfigure(i, weight=33, pad=10)
        for i in range(4):
            frame_contrast.grid_columnconfigure(i, weight=25, pad=0)
        
        #auto contrast
        self.auto_contrast = tk.IntVar()
        ttk.Label(frame_contrast, text='Auto Contrast').grid(row=0, column=0)
        ttk.Checkbutton(frame_contrast, variable=self.auto_contrast, \
            command=self._autoContrast).grid(row=2, column=0)
        # contrast level
        self.contrast_level = tk.IntVar()
        ttk.Label(frame_contrast, text='Contrast').grid(row=0, column=1)
        ttk.Spinbox(frame_contrast, from_=-100, to=100, increment=10, \
            textvariable=self.contrast_level, \
            command=self._contrastLevel).grid(row=2, column=1)
        #sigmoid contrast
        ttk.Label(frame_contrast, text='Sigmoid Contrast').grid(row=0, column=2, columnspan=2)
        self.sigmoid_strength = tk.IntVar()
        ttk.Label(frame_contrast, text='Strength').grid(row=1, column=2)
        ttk.Spinbox(frame_contrast, from_=0, to=20, \
            textvariable=self.sigmoid_strength, \
            command=self._sigmoidalContrast).grid(row=2, column=2)
        self.sigmoid_level = tk.DoubleVar()
        ttk.Label(frame_contrast, text='Level').grid(row=1, column=3)
        ttk.Spinbox(frame_contrast, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.sigmoid_level, \
            command=self._sigmoidalContrast).grid(row=2, column=3)
        ttk.Separator(self.frame).pack(fill=tk.X, pady=5, padx=30, side=tk.TOP)

        #NOISE -----------------------------
        #frame setup
        frame_noise = tk.Frame(self.frame)
        frame_noise.pack(expand=True, fill=tk.X, padx=10, pady=10, side=tk.TOP)
        for i in range(5):
            frame_noise.grid_rowconfigure(i, weight=16, pad=10)
        for i in range(3):
            frame_noise.grid_columnconfigure(i, weight=33, pad=0)

        #enhance
        self.enhance = tk.IntVar()
        ttk.Label(frame_noise, text='Enhance').grid(row=0, column=0)
        ttk.Checkbutton(frame_noise, variable=self.enhance, \
            command=self._autoEnhance).grid(row=1, column=0)
        #despeckle
        self.despeckle = tk.IntVar()
        ttk.Label(frame_noise, text='Despeckle').grid(row=0, column=1)
        ttk.Checkbutton(frame_noise, variable=self.despeckle, \
            command=self._autoDespeckle).grid(row=1, column=1)
        #blur level
        self.blur_level = tk.DoubleVar()
        ttk.Label(frame_noise, text='Blur').grid(row=0, column=2)
        ttk.Spinbox(frame_noise, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.blur_level, \
            command=self._blurLevel).grid(row=1, column=2)
        #kuwahara noise
        # 0-20 max radius
        self.kuwahara_radius = tk.IntVar()
        ttk.Label(frame_noise, text='Kuwahara Denoise').grid(row=2, column=0)
        ttk.Spinbox(frame_noise, from_=0, to=20, \
            textvariable=self.kuwahara_radius, \
            command=self._kuwaharaLevel).grid(row=4, column=0)
        #wavelet noise
        ttk.Label(frame_noise, text='Wavelet Denoise').grid(row=2, column=1, columnspan=2)
        self.wavelet_soft = tk.DoubleVar()
        ttk.Label(frame_noise, text='Softness').grid(row=3, column=1)
        ttk.Spinbox(frame_noise, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.wavelet_soft, \
            command=self._waveletDenoise).grid(row=4, column=1)
        self.wavelet_level = tk.DoubleVar()
        ttk.Label(frame_noise, text='Level').grid(row=3, column=2)
        ttk.Spinbox(frame_noise, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.wavelet_level, \
            command=self._waveletDenoise).grid(row=4, column=2)
        ttk.Separator(self.frame).pack(fill=tk.X, pady=5, padx=30, side=tk.TOP)
        
        #COLOR -----------------------------
        frame_colors = tk.Frame(self.frame)
        frame_colors.pack(expand=True, fill=tk.X, padx=10, pady=10, side=tk.TOP)
        for i in range(4):
            frame_colors.grid_rowconfigure(i, weight=25, pad=10)
        for i in range(4):
            frame_colors.grid_columnconfigure(i, weight=25, pad=0)
        
        #normalize
        self.normalize_colors = tk.IntVar()
        ttk.Label(frame_colors, text='Normalize Colors').grid(row=0, column=0)
        ttk.Checkbutton(frame_colors, variable=self.normalize_colors, \
            command=self._autoColors).grid(row=1, column=0)
        #grayscale
        self.gray = tk.IntVar()
        ttk.Label(frame_colors, text='Grayscale').grid(row=0, column=1)
        ttk.Checkbutton(frame_colors, variable=self.gray, \
            command=self._autoGray).grid(row=1, column=1)
        #black
        self.black_level = tk.DoubleVar()
        ttk.Label(frame_colors, text='Black').grid(row=0, column=2)
        ttk.Spinbox(frame_colors, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.black_level, \
            command=self._blackLevel).grid(row=1, column=2)
        #white
        self.white_level = tk.DoubleVar()
        ttk.Label(frame_colors, text='White').grid(row=0, column=3)
        ttk.Spinbox(frame_colors, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.white_level, \
            command=self._whiteLevel).grid(row=1, column=3)
        #auto gamma
        self.gamma_auto = tk.IntVar()
        ttk.Label(frame_colors, text='Auto Gamma').grid(row=2, column=0)
        ttk.Checkbutton(frame_colors, variable=self.gamma_auto, \
            command=self._autoGamma).grid(row=3, column=0)
        #gamma level
        self.gamma_level = tk.StringVar()#string to include NA
        ttk.Label(frame_colors, text='Gamma Level').grid(row=2, column=1)
        values = ('NA', '0.8', '0.9', '1.0', '1.1', '1.2', '1.3', '1.4', '1.5', \
            '1.6', '1.7', '1.8', '1.9', '2.0', '2.1', '2.2', '2.3')
        ttk.Spinbox(frame_colors, values=values, \
            textvariable=self.gamma_level, \
            command=self._gammaLevel).grid(row=3, column=1)
        #solar level
        self.solar_level = tk.DoubleVar()
        ttk.Label(frame_colors, text='Solarize').grid(row=2, column=2)
        ttk.Spinbox(frame_colors, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.solar_level, \
            command=self._solarLevel).grid(row=3, column=2)
        ttk.Separator(self.frame).pack(fill=tk.X, pady=5, padx=30, side=tk.TOP)

         #SHARP AND BRIGHTNESS -----------------------------
        frame_other = tk.Frame(self.frame)
        frame_other.pack(expand=True, fill=tk.X, padx=10, pady=10, side=tk.TOP)
        for i in range(3):
            frame_other.grid_rowconfigure(i, weight=33, pad=10)
        for i in range(3):
            frame_other.grid_columnconfigure(i, weight=33, pad=0)

        #sharpness
        ttk.Label(frame_other, text='Sharpness').grid(row=0, column=0, columnspan=2)
        self.sharp_sigma = tk.IntVar()
        ttk.Label(frame_other, text='Sigma').grid(row=1, column=0)
        ttk.Spinbox(frame_other, from_=0, to=10, \
            textvariable=self.sharp_sigma, \
            command=self._sharpen).grid(row=2, column=0)
        self.sharp_radius = tk.DoubleVar()
        ttk.Label(frame_other, text='Radius').grid(row=1, column=1)
        ttk.Spinbox(frame_other, from_=0.0, to=1.0, increment=0.1, \
            textvariable=self.sharp_radius, \
            command=self._sharpen).grid(row=2, column=1)
        #brightness
        self.bright_level = tk.IntVar()
        ttk.Label(frame_other, text='Brightness').grid(row=0, column=2)
        ttk.Spinbox(frame_other, from_=-100, to=100, increment=10, \
            textvariable=self.bright_level, \
            command=self._brightLevel).grid(row=2, column=2)
        ttk.Separator(self.frame).pack(fill=tk.X, pady=5, padx=30, side=tk.TOP)

        #---------- SUBMIT IMAGE
        self.frame_submit = ttk.Frame(self.frame)
        self.frame_submit.pack(expand=True, fill=tk.X, padx=10, pady=5, side=tk.TOP)
        self.frame_submit.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
        for i in range(4):
            self.frame_submit.grid_columnconfigure(i, weight=25, pad=0, uniform='column')
        
        # modify based of individual settings
        self.submit = ttk.Button(self.frame_submit, text='Modify Image')
        self.submit.grid(row=0, column=0)

        #modify individual images/all based off curent image settings
        self.mod_all = tk.StringVar(value='Modify')
        self.mod_all_button= ttk.Menubutton(self.frame_submit, textvariable=self.mod_all)
        self.mod_all_button.grid(row=0, column=1, sticky='ew', padx=10)

        # reset indidual settings
        self.reset = ttk.Button(self.frame_submit, text='Reset Image')
        self.reset.grid(row=0, column=2)

        #reset all settings
        self.res_all = tk.StringVar(value='Reset')
        self.res_all_button= ttk.Menubutton(self.frame_submit, textvariable=self.res_all)
        self.res_all_button.grid(row=0, column=3, sticky='ew', padx=10)

    def updateMenus(self):
        ''' pack forget/ re pack widgets with updated upload list '''

        #check if disabled widget and return if so
        try:
            if self.frame.winfo_children()[0].winfo_children()[0].cget('state').string == 'disabled':
                return
        except AttributeError:
            # tkinter is screwy, cget state returns string when enabled and tclobject when disabled
            pass #enabled so proceed

        # forget where packed to reset
        self.mod_all_button.pack_forget()
        self.res_all_button.pack_forget()

        self.mod_all_button = ttk.Menubutton(self.frame_submit, textvariable=self.mod_all)
        self.res_all_button = ttk.Menubutton(self.frame_submit, textvariable=self.res_all)

        # modify menu
        menu = tk.Menu(self.mod_all_button, tearoff=False)
        menu.add_command(label='All', command=self._modifyAll)
        menu.add_separator()
        for upload_id, _ in self.logic.images.working_images.items():
            menu.add_command(label=str(upload_id), command=partial(self._modifyIndividual, upload_id))
        self.mod_all_button.configure(menu=menu)
        self.mod_all_button.grid(row=0, column=1, sticky='ew', padx=10)

        # reset menu
        menu = tk.Menu(self.res_all_button, tearoff=False)
        menu.add_command(label='All', command=self._resetAll)
        menu.add_separator()
        for upload_id, _ in self.logic.images.working_images.items():
            menu.add_command(label=str(upload_id), command=partial(self._resetIndividual, upload_id))
        self.res_all_button.configure(menu=menu)
        self.res_all_button.grid(row=0, column=3, sticky='ew', padx=10)

    def _modifyAll(self):
        ''' apply current wroking image settings to all uploads '''
        for upload_id, _ in self.logic.images.working_images.items():
            self._modifyIndividual(upload_id)

    def _modifyIndividual(self, upload_index):
        ''' execute photo manipulation for current working image settings
        will swap current working image receiver, invoker and settings then reset after complete
        Param:
            upload_index - (int) block_data.WorkingImage.index
        '''
        wi = self.logic.images.getWorkingImage(upload_index) 

        #change the history to what is currently available
        stored_invoker = wi.invoker
        wi.invoker = self.wi.invoker
        # use correct settings
        stored_settings = wi.photo_settings
        wi.photo_settings = self.wi.photo_settings
        # execute commands on image
        stored_receiver = wi.image_manipulator
        reset_image = self.wi.image_manipulator.image #save adjusted image if any

        # execute commands using current settings
        wi.image_manipulator = self.wi.image_manipulator
        wi.image_manipulator.image = wi.tiff.clone()
        wi.invoker.executeCommands()
        wi.tiff_adjusted = wi.image_manipulator.image
        wi.setCanvasImage()

        # reset settings
        wi.invoker = stored_invoker
        wi.photo_settings = stored_settings
        wi.image_manipulator = stored_receiver
        self.wi.image_manipulator.image = reset_image

        #update canvas if currently selected
        if self.logic.wi.index == wi.index:
            is_area_selector_on = self.logic.optimus_menu.word_selector.get()
            self.logic.builders['image'].displayUpload(wi, is_area_selector_on)

    def _resetAll(self):
        ''' reset all images to original state for all uploads '''
        for upload_id, _ in self.logic.images.working_images.items():
            self._resetIndividual(upload_id)

    def _resetIndividual(self, upload_index):
        ''' reset photo settings and image to original for upload
        Param:
            upload_index - (int) block_data.WorkingImage.index
        '''

        wi = self.logic.images.getWorkingImage(upload_index) 
        #clear command history
        wi.invoker.clearHistory()
        #reinitialize photo settings
        wi.photo_settings.resetSettings()

         #display original image
        wi.tiff_adjusted = wi.tiff.clone()#reset tiff
        wi.setCanvasImage()#create PIL

        # update gui if currently selected
        if self.logic.wi.index == wi.index:
            #update gui with current photo settings for wi
            self.logic.builders['alter_image'].updateAlterSettingsGui()
            #show image on canvas
            is_area_selector_on = self.logic.optimus_menu.word_selector.get()
            self.logic.builders['image'].displayUpload(self.wi, is_area_selector_on)
  
    def frameLogic(self, logic):
        ''' commands requiring logic object '''
        self.logic = logic
        self.reset.configure(command=self.logic.resetPhotoImage)
        self.submit.configure(command=self.logic.modifyPhotoImage)

    def updateAlterSettingsGui(self) -> None:
        ''' updates gui settings whenever an image is selected for OCR 
        based off working image settings
        '''
        #current working image settings
        settings = self.wi.photo_settings

        #contrast values
        val = 1 if settings.auto_level_contrast else 0
        self.auto_contrast.set(val)
        self.contrast_level.set(settings.contrast)
        self.sigmoid_strength.set(settings.sigmoid_contrast_strength)
        self.sigmoid_level.set(settings.sigmoid_contrast_level)
        #noise values
        val = 1 if settings.noise_enhance else 0
        self.enhance.set(val)
        val = 1 if settings.despeckle else 0
        self.despeckle.set(val)
        self.kuwahara_radius.set(settings.kuwahara_radius)
        self.wavelet_soft.set(settings.wavelet_soft)
        self.wavelet_level.set(settings.wavelet_level)
        self.blur_level.set(settings.blur_level)
        #color values
        val = 1 if settings.normalize_colors else 0
        self.normalize_colors.set(val)
        self.black_level.set(settings.black_level)
        self.white_level.set(settings.white_level)
        val = 1 if settings.gray else 0
        self.gray.set(val)
        val = 1 if settings.gamma_auto else 0
        self.gamma_auto.set(val)
        self.gamma_level.set(settings.gamma_level)
        self.solar_level.set(settings.solar_level)
        #sharpness brightness
        self.sharp_sigma.set(settings.sharp_sigma)
        self.sharp_radius.set(settings.sharp_radius)
        self.bright_level.set(settings.bright_level)
 
    #--------- contrast methods --------------------------------
    def _autoContrast(self):
        val = True if self.auto_contrast.get() else False
        self.wi.photo_settings.auto_level_contrast = val
        if val:
            self.wi.invoker.orderCommand(val, \
                command=photo_commands.AutoLevelContrastCommand(self.wi.image_manipulator))
        else: #remove command if False
            self.wi.invoker.removeCommand( \
                photo_commands.AutoLevelContrastCommand(self.wi.image_manipulator))

    def _contrastLevel(self):
        val = int(self.contrast_level.get())
        self.wi.photo_settings.contrast = val

        if val != 0:
            self.wi.invoker.orderCommand(val, \
                command=photo_commands.ContrastLevelCommand(self.wi.image_manipulator))
        else: #remove command if set to standard
            self.wi.invoker.removeCommand( \
                photo_commands.ContrastLevelCommand(self.wi.image_manipulator))

    def _sigmoidalContrast(self):
        strength = self.sigmoid_strength.get()
        level = self.sigmoid_level.get()
        self.wi.photo_settings.sigmoid_contrast_strength = strength
        self.wi.photo_settings.sigmoid_contrast_level = level

        if strength != 0 and level != 0.0:
            self.wi.invoker.orderCommand(strength, level, \
                command=photo_commands.SigmoidalContrastCommand(self.wi.image_manipulator))
        else: #remove command if set to standard
            self.wi.invoker.removeCommand( \
                photo_commands.SigmoidalContrastCommand(self.wi.image_manipulator))

    #------------- noise methods --------------------------------
    def _autoEnhance(self):
        val = True if self.enhance.get() else False
        self.wi.photo_settings.noise_enhance = val

        if val:
            self.wi.invoker.orderCommand(val, \
                command=photo_commands.NoiseEnhanceCommand(self.wi.image_manipulator))
        else: #remove command if False
            self.wi.invoker.removeCommand( \
                photo_commands.NoiseEnhanceCommand(self.wi.image_manipulator))

    def _autoDespeckle(self):
        val = True if self.despeckle.get() else False
        self.wi.photo_settings.despeckle = val

        if val:
            self.wi.invoker.orderCommand(val, \
                command=photo_commands.DespeckleCommand(self.wi.image_manipulator))
        else: #remove command if False
            self.wi.invoker.removeCommand( \
                photo_commands.DespeckleCommand(self.wi.image_manipulator))

    def _blurLevel(self):
        blur = self.blur_level.get()
        self.wi.photo_settings.blur_level = blur

        if blur > 0.0:
            self.wi.invoker.orderCommand(blur, \
                command=photo_commands.BlurNoiseCommand(self.wi.image_manipulator))
        else: #remove command if 0.0 blur
            self.wi.invoker.removeCommand( \
                photo_commands.BlurNoiseCommand(self.wi.image_manipulator))
    
    def _kuwaharaLevel(self):
        radius = self.kuwahara_radius.get()
        self.wi.photo_settings.kuwahara_radius = radius

        if radius > 0:
            self.wi.invoker.orderCommand(radius, \
                command=photo_commands.KuwaharaNoiseCommand(self.wi.image_manipulator))
        else: #not setting radius is 0
            self.wi.invoker.removeCommand( \
                photo_commands.KuwaharaNoiseCommand(self.wi.image_manipulator))

    def _waveletDenoise(self):
        soft = self.wavelet_soft.get()
        level = self.wavelet_level.get()

        self.wi.photo_settings.wavelet_soft = soft
        self.wi.photo_settings.wavelet_level = level

        if level > 0.0:
            self.wi.invoker.orderCommand(soft, level, \
                command=photo_commands.WaveletNoiseCommand(self.wi.image_manipulator))
        else: #level is 0 remove command
            self.wi.invoker.removeCommand( \
                photo_commands.WaveletNoiseCommand(self.wi.image_manipulator))

    #------------- color methods --------------------------------
    def _autoColors(self):
        val = True if self.normalize_colors.get() else False
        self.wi.photo_settings.normalize_colors = val

        if val:
            self.wi.invoker.orderCommand(val, \
                command=photo_commands.NormalizeColorsCommand(self.wi.image_manipulator))
        else: #false remove command
            self.wi.invoker.removeCommand( \
                photo_commands.NormalizeColorsCommand(self.wi.image_manipulator))

    def _autoGray(self):
        val = True if self.gray.get() else False
        self.wi.photo_settings.gray = val

        if val:
            self.wi.invoker.orderCommand(val, \
                command=photo_commands.GrayscaleCommand(self.wi.image_manipulator))
        else: #false remove command
            self.wi.invoker.removeCommand( \
                photo_commands.GrayscaleCommand(self.wi.image_manipulator))
    
    def _blackLevel(self):
        level = self.black_level.get()
        self.wi.photo_settings.black_level = level

        if level > 0.0:
            self.wi.invoker.orderCommand(level, \
                command=photo_commands.BlackLevelCommand(self.wi.image_manipulator))
        else: #false remove command
            self.wi.invoker.removeCommand( \
                photo_commands.BlackLevelCommand(self.wi.image_manipulator))

    def _whiteLevel(self):
        level = self.white_level.get()
        self.wi.photo_settings.white_level = level

        if level < 1.0:
            self.wi.invoker.orderCommand(level, \
                command=photo_commands.WhiteLevelCommand(self.wi.image_manipulator))
        else: #false remove command
            self.wi.invoker.removeCommand( \
                photo_commands.WhiteLevelCommand(self.wi.image_manipulator))

    def _autoGamma(self):
        val = True if self.gamma_auto.get() else False
        self.wi.photo_settings.gamma_auto = val

        if val:
            self.wi.invoker.orderCommand(val, \
                command=photo_commands.GammaAutoCommand(self.wi.image_manipulator))
        else: #false remove command
            self.wi.invoker.removeCommand( \
                photo_commands.GammaAutoCommand(self.wi.image_manipulator))

    def _gammaLevel(self):
        level = self.gamma_level.get()
        self.wi.photo_settings.gamma_level = level

        if level != 'NA':
            level = float(level)
            self.wi.invoker.orderCommand(level, \
                command=photo_commands.GammaLevelCommand(self.wi.image_manipulator))
        else: #NA remove command
            self.wi.invoker.removeCommand( \
                photo_commands.GammaLevelCommand(self.wi.image_manipulator))

    def _solarLevel(self):
        level = self.solar_level.get()
        self.wi.photo_settings.solar_level = level

        if level != 0.0:
            self.wi.invoker.orderCommand(level, \
                command=photo_commands.SolarLevelCommand(self.wi.image_manipulator))
        else: #dont set if 0.0
            self.wi.invoker.removeCommand( \
                photo_commands.SolarLevelCommand(self.wi.image_manipulator))

    #------------- sharpen brightness methods --------------------------------
    def _sharpen(self):
        sigma = self.sharp_sigma.get()
        radius = self.sharp_radius.get()
        self.wi.photo_settings.sharp_sigma = sigma
        self.wi.photo_settings.sharp_radius = radius

        if sigma != 0:
            self.wi.invoker.orderCommand(sigma, radius, \
                command=photo_commands.SharpenCommand(self.wi.image_manipulator))
        else: #dont set if standard settings
            self.wi.invoker.removeCommand( \
                photo_commands.SharpenCommand(self.wi.image_manipulator))

    def _brightLevel(self):
        level = self.bright_level.get()
        self.wi.photo_settings.bright_level = level

        if level != 0:
            self.wi.invoker.orderCommand(level, \
                command=photo_commands.BrightLevelCommand(self.wi.image_manipulator))
        else: #dont set if standard settings
            self.wi.invoker.removeCommand( \
                photo_commands.BrightLevelCommand(self.wi.image_manipulator))

