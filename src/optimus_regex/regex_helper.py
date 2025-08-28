


class NumberRangeRegexGenerator(object):
    ######################################################
    #
    # Generate regular expressions for supplied start and end points
    # includes desired decimal precision
    # 
    ######################################################

    def __init__(self):
        pass

    def getRegexes(self, min_range, max_range, min_precision, max_precision):
        ''' get all regular expressions from supplied parameters
        Param:
            number_range - (tuple) of start and end point (int)
                ex. (0, 10) or (5, None)
                start must be >= 0
                end must be greater than start or None
            min_precision -  (int) 0 or greater
            max_precision - None or (int)
                must be greater than min_precision
        '''
        regexes = list()

        # error check for base and precision
        range_error = NumberRangeRegexGenerator.isNumberRangeParamError(min_range, max_range)
        precision_error = NumberRangeRegexGenerator.isPrecisionParamError(min_precision, max_precision)
        if range_error or precision_error:
            return [] #error: send empty regex list

        precision_regex = NumberRangeRegexGenerator.getPrecisionRegex(min_precision, max_precision)

        # only minimum range supplied
        if max_range is None:
            regexes.append(str(min_range)+precision_regex)
            return regexes

        # checks for negative numbers
        if min_range < 0:
            #split minimum and maximum range
            if max_range > 0:
                regexes_pos = self.getRegexes(1, min_range*-1, min_precision, max_precision)
                regexes = self._reverseRegexes(regexes_pos, precision_regex)
                min_range = 0
            # negative range only
            else:
                regexes_pos = self.getRegexes(max_range*-1, min_range*-1, min_precision, max_precision)
                regexes = self._reverseRegexes(regexes_pos, precision_regex)
                return regexes

        # 0 - 10 range
        if (min_range < 10) & (max_range <= 10):
            if max_range == 10:
                regexes.append('[' + str(min_range)[:1] + '-9]' + precision_regex)
                regexes.append('10' + precision_regex)
                return regexes
            else: #max < 10
                regex = '[%d-%d]' % (min_range, max_range)
                regex += precision_regex
                regexes.append(regex)
                return regexes

        # gets the last number in min_range ex: 23 = 3
        min_num_single_digit = int(str(min_range)[-1])

        # if ranges are not within the same tens digit
        if (min_range + (10-min_num_single_digit) < max_range):
            if min_num_single_digit != 0:
                regexes.append(str(min_range)[0:len(str(min_range)) - 1] + '[' + \
                    str(min_num_single_digit) + '-9]' + precision_regex)
                min_range += (10-min_num_single_digit)

        # if min_range is single digit
        if (len(str(min_range)) == 1) & (len(str(max_range)) > 1):
            regexes.append('[' + str(min_range) + '-9]' + precision_regex)
            min_range += (10-min_range) #self._getDiffToNearestTen(min_range)

        # iterate till in X 0 0 0 0 format
        # first digit is not same or not same length
        if (str(min_range)[:1] != str(max_range)[:1]) or (len(str(min_range)) != len(str(max_range))):
            # iterate backwards
            i = len(str(min_range)) - 1
            while (i > 1) and (len(str(min_range)) != len(str(max_range))): 
                regexes.append(str(min_range)[:i-1] + '[' + str(min_range)[i-1:i] + \
                    '-9][0-9]' + self._addDigitQuantifier(len(str(min_range)) - i) + precision_regex)
                min_range += self._getDiffToNextDigit(str(min_range)[i-1:i] + \
                    (len(str(min_range)) - i) * '0')
                i -= 1

        # first digit is same and same length
        elif (str(min_range)[:1] == str(max_range)[:1]) and (len(str(min_range)) == len(str(max_range))):
            # iterate backwards
            i = len(str(min_range)) - 1

            # checks for matching digits
            j = 2
            while str(min_range)[:j] == str(max_range)[:j] and j < i:
                j += 1

            while (str(min_range)[:j] != str(max_range)[:j]) and (i > j):
                regexes.append(str(min_range)[:i-1] + '[' + str(min_range)[i-1:i] + \
                    '-9][0-9]' + self._addDigitQuantifier(len(str(min_range)) - i) + precision_regex)
                min_range += self._getDiffToNextDigit(str(min_range)[i-1:i] + \
                    (len(str(min_range)) - i) * '0')
                i -= 1

        # if not same digit size get up to the correct digit size
        # min_range in X 0 0 0 0 format
        while len(str(min_range)) != len(str(max_range)):
            regexes.append('[' + str(min_range)[:1] + \
                '-9][0-9]' + self._addDigitQuantifier(len(str(min_range)) - 1) + precision_regex)
            min_range += self._getDiffToNextDigit(str(min_range)[:1] + \
                (len(str(min_range)) - 1) * '0')

        # same first digit and length
        # iterate backwards till highest digits match
        i = 1
        while i < len(str(max_range)):
            if str(min_range)[i-1:i] != str(max_range)[i-1:i]:
                if i == 1:
                    regexes.append('[' + str(min_range)[:1] + '-' + str(int(str(max_range)[:1]) - 1) \
                        + '][0-9]' + self._addDigitQuantifier(len(str(min_range)) - i) + precision_regex)
                    min_range = int(str(max_range)[:1] + (len(str(max_range)) - 1) * '0')
                else:
                    regexes.append(str(min_range)[:i-1] + '[' + str(min_range)[i-1:i] + '-' \
                        + str(int(str(max_range)[i-1:i]) - 1) + '][0-9]' \
                        + self._addDigitQuantifier(len(str(min_range)) - i) + precision_regex)
                    min_range = int(str(max_range)[:i] + (len(str(max_range)) - i) * '0')
            i += 1

        # last digit
        if str(max_range)[i-1:i] != 0:
            regexes.append(str(min_range)[:i-1] + '[' + str(min_range)[i-1:i] + '-' \
                + str(max_range)[i-1:i] + ']' + precision_regex)
        else:
            regexes.append(str(max_range) + precision_regex)
                    
        return regexes


    def _addDigitQuantifier(self, i):
        ''' adds {} with index quantifier
        Param:
            i - (int) index repeating a preceding digit
        '''
        return '{%d}' % i if i > 1 else ''


    def _getDiffToNextDigit(self, num):
        ''' go to the next digit * 10s place if between digit places
        Param:
            num - (int)
        Return:
            (int) total difference between digit places
        '''
        nearestDigit = 0
        i = 1
        while i < len(str(num)):
            tempNum = str(num)[i-1:i]
            count = 0

            if i == 1:
                while int(tempNum) < 10:
                    tempNum = str(int(tempNum) + 1)
                    count += 1
                tempNum = str(count)

            j = i
            while j < len(str(num)):
                tempNum += "0"
                j += 1

            if i == 1:
                nearestDigit += int(tempNum)
            else:
                nearestDigit -= int(tempNum)   
            i += 1 
        return nearestDigit


    # used for negative ranges
    def _reverseRegexes(self, regexes, precision):
        ''' reverses positive regexes that have been addeed. must be called in beginning or will overwrite
        Param:
            regexes - (list) of regular expression strings
            precision - (str) regex precision string
        Return:
            (list) of altered regular expression strings
        '''
        reversed_regs = list()
        for regex in regexes:
            if regex == '[0-9]'+precision: #will call when max is 0 and swapping neg
                reversed_regs.append('-[1-9]'+precision)
                reversed_regs.append('0'+precision)
            else:
                reversed_regs.append('-'+regex)
        return reversed_regs

    @staticmethod
    def getPrecisionRegex(fixed_precision, variable_precision):
        ''' get add on precision regex string for precision supplied
        Param:
            fixed_precision - (int) minimum precision 
                0 or greater
            variable_precision - (None) or (int)
                must be greater than fixed_precision
        Returns:
            (str) regular expression for precision
        '''
        #error: don't respond with precision regex
        if NumberRangeRegexGenerator.isPrecisionParamError( \
            fixed_precision, variable_precision):
            return '' 

        #no max given
        if variable_precision is None: 
            if fixed_precision > 0: # decimal and exact precision required
                return '[.][0-9]{%d}' % (fixed_precision)
            else:
                return '' #no precision allowed only ints
        else: #max precision included
            if fixed_precision == 0:
                #optional decimal and precision up to max
                #TODO this matches '.' without following digits
                return '([.][0-9]{0,%d})?' % (variable_precision)
            else: #decimal and range from min to max required
                return '[.][0-9]{%d,%d}' % (fixed_precision, variable_precision)

    @staticmethod
    def isNumberRangeParamError(min_range, max_range):
        ''' ensure values passed (or will be passed) correctly to regex generator
        Param:
            min_range - (int) base minimum number
            max_range - (int) base maximum number
        Returns:
            (bool) - True if error exists, False othersie
        '''
        #verify base value
        if min_range is None: #minimum range
            return True
        elif max_range is not None: #max range less than min
            if max_range <= min_range:
                return True
        
        return False #no errors found

    @staticmethod
    def isPrecisionParamError(min_prec, max_prec):
        ''' ensure values passed (or will be passed) correctly to regex generator
        Param:
            min_prec - (int) 0 or greater
            max_prec - (None) or (int)
                must be greater than min_prec if set
        Returns:
            (bool) - True if error exists, False othersie
        '''
        #verify precision values
        if min_prec is None: #min prec must be provided
            return True
        elif min_prec < 0: #min prec must be 0 or greater
            return True
        elif max_prec is not None: #max prec must be greater than min
            if max_prec <= min_prec:
                return True
        
        return False #no errors found


class OptimusRegex(object):
    ''' class for handling regular expression tools within Optimus OCR application '''
    
    START = '(^)?(?(1)(?<=^)|(?<=\\s))' #no characters before
    END = '(?=\\s|$)' #no characters after word
    END_PUNCTUATION = '[.!?,:;]?' #allow certain punctuation
    INLINE_CASE_INSENSITIVE = '(?i)'
        
    def __init__(self):
        pass

    @staticmethod
    def getWordRegexes(word, regexes, case_insensitive=False, upper_case=False, lower_case=False, \
        is_punct_optional=False) -> list:
        ''' append one or more regular expressions for a single word to a regex dict depending on needs/modifiers
        will uppercase ,lowercase, ignore case, add ending punctuation and
        ignoring all surrounding whitespace and block surrounding word characters.

        Param:  
            word - (str) base to create regex
            regex - (dict) key is word, value is regex pattern
            case_insensitive - (bool) add case insensitive regex 
                (or exact if not insensitive)
            upper_case - (bool) add upper cased regex
            lower_case - (bool) add lower cased regex
            is_punct_optional - (bool) allow ending sentence punctation from END_PUNCTUATION
        Return
            (dict) of modified regex dict param
        '''

        # if ignore case will only add one key
        
        #add case insensitivity after beggining
        #add optional punctuation to end before end
        #add beginning
        #add end
        if case_insensitive:
            pattern_build = word.upper()
            #remove duplicates if case insensitive
            for word_r in list(regexes.keys()): #cant iterate and delete dict
                if pattern_build == word_r.upper():
                    del regexes[word_r]

            for word_r, _ in regexes.items():
                #same key not needed since adding case sensitive
                if pattern_build == word_r.upper():
                    del regexes[word_r]
                    # regexes.pop(word_r)

            #add optional punctuation
            
            if is_punct_optional: #append optional pattern to end of word
                pattern_build += OptimusRegex.END_PUNCTUATION
            # add word boundary and case insensitive and append to dict
            # upper case key as is case insensitive
            regexes[word.upper()] = OptimusRegex.INLINE_CASE_INSENSITIVE + \
                OptimusRegex.wrapWordProtection(pattern_build)
      
            return regexes #ignore upper/lower/case sensitive
        else: #case sensitive options

            #append case sensitive word if doesnt already exist
            if word not in regexes.keys():
                pattern_build = word
                if is_punct_optional: #append optional pattern to end of word
                    pattern_build += OptimusRegex.END_PUNCTUATION
                regexes[word] = OptimusRegex.wrapWordProtection(pattern_build)

            #upper case
            upper = word.upper()
            if upper_case and upper not in regexes.keys():
                if is_punct_optional: #append optional pattern to end of word
                    upper += OptimusRegex.END_PUNCTUATION
                regexes[word.upper()] = OptimusRegex.wrapWordProtection(upper)
                # regexes.append(OptimusRegex.wrapWordProtection(word.upper()))

            #lower case
            lower = word.lower()
            if lower_case and lower not in regexes.keys():
                if is_punct_optional: #append optional pattern to end of word
                    lower += OptimusRegex.END_PUNCTUATION
                regexes[word.lower()] = OptimusRegex.wrapWordProtection(lower)

        return regexes

    @staticmethod
    def wrapWordProtection(word):
        ''' start and end word with ability to ignore whitespace and not allow surrounding word characters
        Param: 
            word - (str) partial regex or base
            compiled - (bool) convert word to re.Pattern object
                default False
        Return:
            (str) of regex
        '''
        return OptimusRegex.START + word + OptimusRegex.END