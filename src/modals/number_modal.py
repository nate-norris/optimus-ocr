import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox #error alert
from functools import partial

from scrollbar.label_scroller import LabelScroller
from optimus_regex.regex_helper import NumberRangeRegexGenerator
from optimus_regex.regex_helper import OptimusRegex

class DataTypeNumberModal(object):
    ######################################################
    # create regular expressions for an int or float
    # can add number ranges, inclusion and exclusion numbers, select precision
    # logic is caller that will take regexes created
    # modal will popup on toplevel of tk root
    # ignoring punctuation applies to standard .!?,:; characters only at end of word
    ######################################################

    def __init__(self, root, logic):
        ''' 
        Param:
            root - tk root origin
            logic - implement when returning regex to caller
        '''
        
        self.top = tk.Toplevel(root)
        self.top.title('Create Number Datatype')
        self.top.geometry('700x600')
        self.top.resizable(False, False)

        self.logic = logic

        self.ranges = list() #list of tuples: start and end

        #frame setup
        self.frame = ttk.Frame(self.top)
        self.frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=10, side=tk.TOP)
        #rows
        self.frame.grid_rowconfigure(0, weight=5, pad=0, uniform='row')
        self.frame.grid_rowconfigure(1, weight=20, pad=0, uniform='row')
        self.frame.grid_rowconfigure(2, weight=10, pad=0, uniform='row')
        self.frame.grid_rowconfigure(3, weight=3, pad=0, uniform='row')
        #columns
        self.frame.grid_columnconfigure(0, weight=33, pad=0, uniform='column')
        self.frame.grid_columnconfigure(1, weight=20, pad=0, uniform='column')
        self.frame.grid_columnconfigure(2, weight=33, pad=0, uniform='column')
        self.frame.grid_columnconfigure(3, weight=33, pad=0, uniform='column')

        self.addWidgets()

    def addWidgets(self):

        # precision
        frame1 = tk.Frame(self.frame)
        frame1.grid(row=0, column=0, columnspan=2, sticky='nsew', padx=3)
        ttk.Label(frame1, text='Precision').pack(anchor='w', padx=(20,0))
        ttk.Separator(frame1, orient=tk.HORIZONTAL)\
            .pack(fill=tk.X, padx=(40,0), pady=5) 
        #fixed precision
        ttk.Label(frame1, text='Fixed').pack(side=tk.LEFT, padx=(20, 10))
        self.fixed_precision = tk.IntVar()
        choices = (0, 1, 2, 3, 4, 5, 6, 7)
        fixed_optionmenu = ttk.OptionMenu(frame1, self.fixed_precision, \
            choices[0], *choices)
        fixed_optionmenu.pack(side=tk.LEFT, padx=(0, 10))
        # precision_optionmenu.bind('<Configure>', self.dataTypeCreation)
        #variable precision
        ttk.Label(frame1, text='Variable').pack(side=tk.LEFT, padx=(0, 10))
        self.variable_precision = tk.StringVar()
        choices = ('NA', 0, 1, 2, 3, 4, 5, 6, 7)
        variable_optionmenu = ttk.OptionMenu(frame1, self.variable_precision, \
            choices[0], *choices)
        variable_optionmenu.pack(side=tk.LEFT, padx=(0, 10))

        #add range
        frame2 = tk.Frame(self.frame)
        frame2.grid(row=1, column=0, columnspan=2, sticky='nsew', padx=3, pady=(8,0))
        #title
        ttk.Label(frame2, text='Range').pack(anchor='w', padx=(20,0))
        ttk.Separator(frame2, orient=tk.HORIZONTAL)\
            .pack(fill=tk.X, padx=(40,0), pady=5)
        # entry
        frame2_inner = tk.Frame(frame2)
        frame2_inner.pack(padx=0, pady=10, fill=tk.BOTH)
        ttk.Label(frame2_inner, text='Start').grid(row=0, column=2)
        ttk.Label(frame2_inner, text='End').grid(row=0, column=3)
        ttk.Button(frame2_inner, text='Add Range', command=self.addRange)\
            .grid(row=1, column=0, columnspan=2, padx=(20,10))
        self.start_entry = tk.IntVar()
        ttk.Entry(frame2_inner, textvariable=self.start_entry, width=8)\
            .grid(row=1, column=2, padx=(0,10))
        self.end_entry = tk.IntVar()
        ttk.Entry(frame2_inner, textvariable=self.end_entry, width=8)\
            .grid(row=1, column=3)
        #scrollbar
        self.add_range_frame = tk.Frame(frame2, relief=tk.SUNKEN)
        # self.add_range_frame.pack_propagate(False)
        self.add_range_frame.pack(padx=(20,0), pady=5, fill=tk.BOTH, expand=True)
        self.scroll_range = LabelScroller(self.add_range_frame)
        self.scroll_range.pack()

        #frame for inclusion
        frame5 = tk.Frame(self.frame)
        frame5.grid(row=0, column=2, rowspan=2, sticky='nsew')
        #inclusion enumeration
        ttk.Label(frame5, text='Inclusions').pack(anchor='w', padx=(20, 0))
        ttk.Separator(frame5, orient=tk.HORIZONTAL)\
            .pack(fill=tk.X, padx=20, pady=5)
        frame5_inner1 = tk.Frame(frame5)
        frame5_inner1.pack(padx=20, pady=10, fill=tk.BOTH)
        ttk.Button(frame5_inner1, text='Add', command=self.addInclusion)\
            .pack(side=tk.LEFT, padx=(5, 10))
        self.inclusion_entry = tk.IntVar()
        ttk.Entry(frame5_inner1, textvariable=self.inclusion_entry, width=10)\
            .pack(side=tk.LEFT)
        self.add_inclusion_frame = tk.Frame(frame5, relief=tk.SUNKEN) #height=120
        # self.add_inclusion_frame.pack_propagate(False)
        self.add_inclusion_frame.pack(padx=20, pady=5, fill=tk.BOTH, expand=True)
        self.scroll_inclusion = LabelScroller(self.add_inclusion_frame)
        self.scroll_inclusion.pack()

        frame6 = tk.Frame(self.frame)
        frame6.grid(row=0, column=3, rowspan=2, sticky='nsew')
        ttk.Label(frame6, text='Exclusions').pack(anchor='w', padx=(20, 0))
        ttk.Separator(frame6, orient=tk.HORIZONTAL)\
            .pack(fill=tk.X, padx=20, pady=5)
        frame6_inner2 = tk.Frame(frame6)
        frame6_inner2.pack(padx=20, pady=10, fill=tk.BOTH)
        ttk.Button(frame6_inner2, text='Add', command=self.addExclusion)\
            .pack(side=tk.LEFT, padx=(5, 10))
        self.exclusion_entry = tk.IntVar()
        ttk.Entry(frame6_inner2, textvariable=self.exclusion_entry, width=10)\
            .pack(side=tk.LEFT)
        self.add_exclusion_frame = tk.Frame(frame6, relief=tk.SUNKEN) #, height=120
        # self.add_exclusion_frame.pack_propagate(False)
        self.add_exclusion_frame.pack(padx=20, pady=5, fill=tk.BOTH, expand=True)
        self.scroll_exclusion = LabelScroller(self.add_exclusion_frame)
        self.scroll_exclusion.pack()

        #name entry
        frame3 = tk.Frame(self.frame)
        frame3.grid(row=2, column=0, columnspan=2, sticky='nsew')
        ttk.Label(frame3, text='Name').grid(row=0, column=0, sticky='w', padx=(20,0), pady=(10,0))
        self.name_entry = tk.StringVar()
        self.name_entry.set(self.logic.db.recommendedDatatypeName())
        ttk.Entry(frame3, textvariable=self.name_entry, width=40).grid(row=1, column=0, padx=20, pady=10)
        #ignore punctuation
        self.punctuation = tk.BooleanVar()
        ttk.Checkbutton(frame3, text='Ignore Punctuation', variable=self.punctuation). \
            grid(row=2, column=0, sticky='w', padx=(20,0), pady=(5,0))

        #description entry
        description_frame = tk.Frame(self.frame)
        description_frame.pack_propagate(False)
        description_frame.grid(row=2, column=2, columnspan=2, sticky='nsew', padx=(20,40))
        ttk.Label(description_frame, text='Description').pack(anchor=tk.W, pady=(10,0))
        self.description = tk.Text(description_frame, bg='white')
        self.description.pack(pady=10)

        #save button
        frame7 = tk.Frame(self.frame)
        frame7.grid(row=3, column=0, columnspan=4, sticky='nsew')
        save = ttk.Button(frame7, text='Save')
        # save.grid(row=2, column=0, sticky='sw', padx=(0,20))
        save.pack(fill=tk.X, padx=40, pady=(10,0))
        save.bind('<Button-1>', self.saveNumber)     

    def addRange(self):
        #return if not number
        try:
            start_u = self.start_entry.get()
            end_u = self.end_entry.get()
        except Exception:
            return
        #determine start and end
        if start_u == end_u:
            return
        elif start_u < end_u:
            start = start_u
            end = end_u
        else:
            start = end_u
            end = start_u
        #add to list and scrollbar
        text = str(start) + '  ->  ' + str(end)
        if text not in self.scroll_range.text:
            self.scroll_range.add(text) #add to scrollbar
            self.ranges.append((start, end)) #save reference

    def addInclusion(self):
        try:
            number = self.inclusion_entry.get()
        except Exception:
            return
        if number not in self.scroll_inclusion.text:
            self.scroll_inclusion.add(number)

    def addExclusion(self):
        try:
            number = self.exclusion_entry.get()
        except Exception:
            return
        if number not in self.scroll_exclusion.text:
            self.scroll_exclusion.add(number)
 
    def close(self):
        ''' close the modal '''
        self.top.destroy()


    def saveNumber(self, event):
        ''' save number ranges provided from user as regular expressions '''

        def getNumberRanges():
            ''' split user added number ranges correctly by range, inclusions and exclusions
            Return: (list) of (tuple) start and end points
                        [(start1, end1), (start2, end2)]
            '''
            sorted_indv_numbers = list()
            #individual numbers in range
            for s, e in self.ranges:
                for i in range(s, e+1):
                    if i not in sorted_indv_numbers:
                        sorted_indv_numbers.append(i)
            #add individual numbers
            for add in self.scroll_inclusion.text:
                add = int(add)
                if add not in sorted_indv_numbers:
                    sorted_indv_numbers.append(add)
            #remove unwanted numbers
            for remove in self.scroll_exclusion.text:
                remove = int(remove)
                if remove in sorted_indv_numbers:
                    sorted_indv_numbers.remove(remove)
            sorted_indv_numbers.sort()

            ranges = list()#new ranges
            start = None
            for index, number in enumerate(sorted_indv_numbers):
                if start is None: #reset start if on new range
                    start = number
                try:
                    #break in the range detected
                    if sorted_indv_numbers[index+1] != number+1:
                        if number == start: #no range single number
                            end = None
                        else:
                            end = number
                        ranges.append((start, end))
                        start = None
                except IndexError:
                    #last index in list
                    if number == start: #no range single number
                        end = None
                    else:
                        end = number
                    ranges.append((start, end))
                    break #add end of sorted number

            return ranges

        def verifyEntries(name, description, ranges, min_p, max_p):
            ''' verify user entered correct info to create datatype
            Param:
                name - (str) name of datatype
                desription - (str) description of datatype
                ranges - (list) of (tuple) start and end points
                    [(start1, end1), (start2, end2)]
                min_p - (int) 0 or greater
                max_p - (None) or int
                    must be greater than min_p
            Returns:
                (bool) True on success, False otherwise
            '''
            #name correct
            name_clear = False
            if not self.logic.db.datatypeNameExists(name) and name != '':
                name_clear = True
            #precision correct
            precision_clear = not NumberRangeRegexGenerator.isPrecisionParamError(min_p, max_p)

            #all correct
            if name_clear and precision_clear and description != '' and len(ranges) != 0:
                return True
            else:
                return False

        # user entries
        name = self.name_entry.get()
        description = self.description.get('1.0', 'end').strip()

        # regex entries
        min_p = self.fixed_precision.get() #min precision
        #maximum precision
        variable_p = self.variable_precision.get()
        max_p = None if variable_p == 'NA' else int(variable_p)
        #correct number ranges
        ranges = getNumberRanges() 

        #verify no issues
        if not verifyEntries(name, description, ranges, min_p, max_p):
            warning = ''
            warning += 'Please fill provide a unique name, description and number or range of numbers.\n'
            warning += 'Also ensure variable precision is greater than fixed precision.'
            tkMessageBox.showwarning(title="DATATYPE ERROR", message=warning, parent=self.top)
            return

        # create the regular expressions for the provided number ranges
        regex_generator = NumberRangeRegexGenerator()
        regexes = list()
        for range_ in ranges:
            #list of regexes for a specific range
            new_adds = regex_generator.getRegexes(range_[0], range_[1], min_p, max_p)
            #add optional punctuation
            if self.punctuation.get():
                new_adds = [x+OptimusRegex.END_PUNCTUATION for x in new_adds]
            #add start and end word boundaries
            new_adds = [OptimusRegex.START+x+OptimusRegex.END for x in new_adds]
            #append new ranges to master list
            regexes.extend(new_adds)
        
        #insert into database
        self.logic.db.newDatatype(name, description, regexes)
        self.close() #close the modal