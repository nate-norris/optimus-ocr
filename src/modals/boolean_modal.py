import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox#error alert 
from functools import partial

from scrollbar.label_scroller import LabelScroller
from optimus_regex.regex_helper import OptimusRegex

class DataTypeBooleanModal(object):
    ######################################################
    # create a boolean datatype and store all boolean regexes
    # standard boolean options available with case sensitivity options
    # ignoring punctuation applies to standard .!?,:; characters only at end of word
    # logic is caller that will take regexes created
    # modal will popup on toplevel of tk root
    ######################################################

    def __init__(self, root, logic):
        self.top = tk.Toplevel(root)
        self.top.title('Create Boolean Datatype')
        self.top.geometry('600x620')
        self.top.resizable(False, False)
        self.logic = logic

        self.frame = ttk.Frame(self.top)
        self.frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10, side=tk.TOP)
        for i in range(17):
            self.frame.grid_rowconfigure(i, weight=10, pad=10)
        for i in range(4):
            self.frame.grid_columnconfigure(i, weight=25, pad=0)

        self.addWidgets()

    def addWidgets(self):

        # ------------------ truth widgets
        ttk.Label(self.frame, text='True Values').grid(row=0, column=0, \
            columnspan=4, ipady=0)
        ttk.Separator(self.frame, orient=tk.HORIZONTAL)\
            .grid(row=1,column=0, columnspan=4, sticky='ew', padx=100)
        #standard true values
        self.true = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='TRUE', variable=self.true).grid(row=2, column=0, sticky='e')
        self.t = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='T', variable=self.t).grid(row=2, column=1)
        self.one = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='1', variable=self.one).grid(row=2, column=2)
        self.yes = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='YES', variable=self.yes).grid(row=2, column=3, sticky='w')
        #scrollbar truth
        self.truth_entry = tk.StringVar()
        add_true_frame = tk.Frame(self.frame, relief=tk.SUNKEN, height=120)
        self.scroll_truth = LabelScroller(add_true_frame, width=500)
        ttk.Entry(self.frame, textvariable=self.truth_entry, width=35).grid(row=3, column=0, columnspan=3, \
            sticky='e', padx=(0,10))
        ttk.Button(self.frame, text='Add Truth Value', \
            command=partial(self.addTrueFalse, self.truth_entry, self.scroll_truth))\
            .grid(row=3, column=3, sticky='w')
        add_true_frame.pack_propagate(False)
        add_true_frame.grid(row=4, column=0, columnspan=4, rowspan=1, sticky='nsew', padx=20)
        self.scroll_truth.pack()

        # ------------------ false widgets
        ttk.Label(self.frame, text='False Values').grid(row=7, column=0, \
            columnspan=4, ipady=5)
        ttk.Separator(self.frame, orient=tk.HORIZONTAL)\
            .grid(row=8,column=0, columnspan=4, sticky='ew', padx=100)
        #standard false values
        self.false = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='FALSE', variable=self.false).grid(row=9, column=0, sticky='e')
        self.f = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='F', variable=self.f).grid(row=9, column=1)
        self.zero = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='0', variable=self.zero).grid(row=9, column=2)
        self.no = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='NO', variable=self.no).grid(row=9, column=3, sticky='w')
        #scrollbar false
        self.false_entry = tk.StringVar()
        add_false_frame = tk.Frame(self.frame, relief=tk.SUNKEN, height=120)
        self.scroll_false = LabelScroller(add_false_frame, width=500)
        ttk.Entry(self.frame, textvariable=self.false_entry, width=35).grid(row=10, column=0, columnspan=3, \
            sticky='e', padx=(0,10))
        ttk.Button(self.frame, text='Add False Value', \
            command=partial(self.addTrueFalse, self.false_entry, self.scroll_false)) \
            .grid(row=10, column=3, sticky='w')
        add_false_frame.pack_propagate(False)
        add_false_frame.grid(row=11, column=0, columnspan=4, rowspan=1, sticky='nsew', padx=20)
        self.scroll_false.pack()

        # ------------------ case sensitivity
        ttk.Label(self.frame, text='Case Sensitivity').grid(row=12, column=0, \
            columnspan=4, ipady=3)
        ttk.Separator(self.frame, orient=tk.HORIZONTAL)\
            .grid(row=13,column=0, columnspan=4, sticky='ew', padx=100)
        self.upper = tk.BooleanVar()
        self.upper_check = ttk.Checkbutton(self.frame, text='UPPER', variable=self.upper)
        self.upper_check.grid(row=14, column=0, sticky='e')
        self.upper_check.config(state=tk.DISABLED)
        self.lower = tk.BooleanVar()
        self.lower_check = ttk.Checkbutton(self.frame, text='LOWER', variable=self.lower)
        self.lower_check.grid(row=14, column=1)
        self.lower_check.config(state=tk.DISABLED)
        self.insensitivity = tk.BooleanVar()
        self.insensitivity.set(True)
        ttk.Radiobutton(self.frame, text='SENSITIVE', variable=self.insensitivity, value=False, \
            command=self.enableDisableUpperLower).grid(row=14, column=2)
        ttk.Radiobutton(self.frame, text='INSENSITIVE', variable=self.insensitivity, value=True, \
            command=self.enableDisableUpperLower).grid(row=14, column=3, sticky='w')
        
        #unique name
        ttk.Label(self.frame, text='Name').grid(row=15, column=0)
        self.name_entry = tk.StringVar()
        self.name_entry.set(self.logic.db.recommendedDatatypeName())
        ttk.Entry(self.frame, textvariable=self.name_entry, width=35).grid(row=15, column=1, columnspan=2, \
            sticky='w', padx=(20,0))
        #ignore punctuation
        self.punctuation = tk.BooleanVar()
        ttk.Checkbutton(self.frame, text='Ignore Punctuation', variable=self.punctuation). \
            grid(row=15, column=3, sticky='w')
        #description
        description_frame = tk.Frame(self.frame, height=70)
        description_frame.pack_propagate(False)
        description_frame.grid(row=16, column=0, columnspan=4, sticky='nsew', padx=20, pady=(5,0))
        ttk.Label(description_frame, text='Description').pack(side=tk.LEFT)
        self.description = tk.Text(description_frame, bg='white')
        self.description.pack(padx=(18,0), side=tk.RIGHT)
        #save boolean
        save_frame = tk.Frame(self.frame, height=30)
        save_frame.pack_propagate(False)
        save_frame.grid(row=17, column=0, columnspan=4, sticky='nsew', padx=20, pady=(10,0))
        ttk.Button(save_frame, text='Save', command=self.saveBoolean) \
            .pack(side=tk.RIGHT)

    def addTrueFalse(self, entry, scrollbar):
        import re
        
        text = entry.get()
        text = text.strip()
        #determine if errors in entry
        error = False
        if text == '':
            return
        if re.search(r'\s', text): #space in text
            error = True
        elif text in scrollbar.text: #string already exists in scrollbar
            error = True
        
        if error:
            tkMessageBox.showwarning(title='DATATYPE ERROR', \
                message='Please fill out a unique boolean without any spaces.', parent=self.top)
        else:
            scrollbar.add(text)
            entry.set('')
        
    def enableDisableUpperLower(self):
        if self.insensitivity.get():
            self.lower_check.config(state=tk.DISABLED)
            self.upper_check.config(state=tk.DISABLED)
        else:
            self.lower_check.config(state=tk.NORMAL)
            self.upper_check.config(state=tk.NORMAL)

    def saveBoolean(self):
        ''' verify user boolean entries and save all regular expressions asssociated to datatype '''

        def getEntries():
            ''' get boolean value entries
            Returns: (tuple)
            '''
            #list of manual true and false options
            man_true = self.scroll_truth.text
            man_false = self.scroll_false.text
            #associate boolean value with text
            autos = list() #list of boolean/text tuples
            autos.append((self.true.get(), 'TRUE'))
            autos.append((self.t.get(), 'T'))
            autos.append((self.one.get(), '1'))
            autos.append((self.yes.get(), 'YES'))
            autos.append((self.false.get(), 'FALSE'))
            autos.append((self.f.get(), 'F'))
            autos.append((self.zero.get(), '0'))
            autos.append((self.no.get(), 'NO'))
            #name 
            name = self.name_entry.get()
            #description
            description = self.description.get('1.0', 'end').strip()
            return (man_true, man_false, autos, name, description)

        def verifyEntries(manual_t, manual_f, autos, name, description) -> bool:
            ''' verify user has provided correct entries for a boolean datatype
            Param:
                manual_t - (list) true values
                manual_f - (list) false values
                autos - (list) of (tuple) with ((bool), (str)) corresponding to
                    if a particular auto true/false is set
                name - user provided name
                description - user provided description
            Returns:
                True on pass, False on failure
            '''
            # determine if any auto selections
            any_autos_true = False
            for auto in autos:
                if auto[0] == True:
                    any_autos_true = True
                    break  
            # verify name is correct
            name_clear = False
            if not self.logic.db.datatypeNameExists(name) and name != '':
                name_clear = True
            
            #ensure form is filled out
            if not name_clear or description == '' or (not any_autos_true and \
                len(manual_t) == 0 and len(manual_f) == 0):
                return False
            else:
                return True

        man_true, man_false, autos, name, description = getEntries()
        if not verifyEntries(man_true, man_false, autos, name, description):
            tkMessageBox.showerror(title='DATATYPE ERROR', \
                message='Please provide a unique name, datatype and description.', parent=self.top)
            return

        #apply case sensitivity and punctation ignoring
        is_sensitive = self.insensitivity.get()
        is_upper = self.upper.get()
        is_lower = self.lower.get()
        ignore_punct = self.punctuation.get()

        regexes = dict() #list of regular expressions
        #standard options
        for auto in autos:
            if auto[0] == True:
                regexes = OptimusRegex.getWordRegexes(auto[1], regexes, case_insensitive=is_sensitive, \
                    upper_case=is_upper, lower_case=is_lower, is_punct_optional=ignore_punct)
        #manual options
        for text in man_true:
            regexes = OptimusRegex.getWordRegexes(text, regexes, case_insensitive=is_sensitive, \
                upper_case=is_upper, lower_case=is_lower, is_punct_optional=ignore_punct)
        for text in man_false:
            regexes = OptimusRegex.getWordRegexes(text, regexes, case_insensitive=is_sensitive, \
                upper_case=is_upper, lower_case=is_lower, is_punct_optional=ignore_punct)
        
        #insert into database
        self.logic.db.newDatatype(name, description, list(regexes.values()))
        self.close() #close the modal
 
    def close(self):
        ''' close the modal '''
        self.top.destroy()