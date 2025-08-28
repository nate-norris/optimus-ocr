import re
import random
import sys

from optimus_regex.number_range_regex import NumberRangeRegexGenerator

class RegexTester(object):
    ######################################################
    # thouroughly test NumberRangeRegexGenerator
    # contains standard manual tests as well as dynamic testing
    # dynamic testing (beast_mode) will create test data, 
    #   assert if it should pass, 
    #   and then assert that the regex match was what was predicted
    ######################################################

    def __init__(self, beast_mode=False):
        self.generator = NumberRangeRegexGenerator()

        if beast_mode:
            self.beastMode()
        else:
            self.standardMode()


    def beastMode(self):
        ''' create random test samples and assert that they failed or passed as they should
        will call regular expression generator to determine if a match was made
        '''


        while(True):

            #test data created
            min_num, max_num = self._getMinMax()
            min_prec, max_prec = self._getPrecision()
            test_value = self._getTestValue(min_num, max_num)
            reason, test_assert = self._determinePassFail(min_num, max_num, \
                min_prec, max_prec, test_value)
            print('------TEST DATA:')
            mnn = '{:,}'.format(min_num)
            if max_num:
                mxn = '{:,}'.format(max_num)
            else:
                mxn = 'None'
            print('min:'+mnn+', max:'+mxn+\
                ', precision: '+str(min_prec)+'-'+str(max_prec))
            pf = 'PASS' if test_assert else 'FAIL'
            tv = '{:,}'.format(test_value)
            print('test value: '+tv+' will '+pf+' because '+reason)

            # regexes from test data
            regexes = self.generator.getRegexes(\
                min_num, max_num, min_prec, max_prec)
            matched = False
            for regex in regexes:
                match = re.fullmatch(regex, str(test_value))
                if match: # only need one regex to match our test
                    matched = True
                    break

            if matched != test_assert:
                #string setup
                regex_match = 'MATCHED' if test_assert else 'NOT MATCHED'
                print('-------- FAILED TEST --------')
                print('regex should have: ', regex_match)
                sys.exit()

            else:
                 print('-------- PASSED TEST --------')


    def _determinePassFail(self, min_num, max_num, min_prec, max_prec, test_value):
        ''' return reason for failure if it fails or state i should pass
        Return tuple (reason for passing string, boolean of pass/fail)
        '''
        try:
            test_value = str(test_value)
            test_split = test_value.split('.')
            base_test = int(test_split[0])
            prec_test = test_split[1]
        except IndexError:
            #no decimal places on test value
            prec_test = None
        
        #pass base with range
        try:
            if base_test < min_num:
                return ('base min below minimum', False)
            elif base_test > max_num:
                return ('base max above maximum', False)
        except TypeError:
            #None type for max_num
            #must match perfect
            if base_test != min_num:
                return ('base value was not exact', False)

        if prec_test is None:
            if min_prec > 0:
                return ('no precision when required by min prec', False)
        #pass precision?
        try:
            #no precision and there should be
            if prec_test is None:
                if min_prec > 0:
                    return ('no precision when required by min prec', False)
                elif max_prec > 0 and min_prec > 0:
                    #if min at zero no precision required
                    #max must be greater thatn zero/not None to be required
                    return('no precision when required by max prec, min precision req was > 0', False)
        except TypeError:
            #min precisions was zero and max precision was None
            # no precision requirement
            pass 

        if prec_test != None:
            len_precision = len(prec_test)
            if len_precision < min_prec:
                return ('precision out of minimum bounds', False)
            elif max_prec != None:
                if len_precision > max_prec:
                    return ('precision out of maximum bounds', False)
            elif max_prec is None and (len_precision != min_prec):
                return('precision value was not exact', False)

        return ('I said so', True) #passed all tests
        
    def _getMinMax(self):
        ''' get a sample min and max range 
        min will always be set, maximum will either be None or a value always above min
        '''
        #min and max range from -9million.. to 9million...
        min_num = random.randint(-9_999_999, 9_999_998) #leave off 9_999_999
        #randomly assign no maximum range
        max_available = random.randint(0,100)
        if max_available > 90:
            max_num = None
        else:
            max_num = random.randint(min_num+1, 9_999_999)
        
        return (min_num, max_num)

    def _getPrecision(self):
        ''' get a sample min and max precision
        max precision can be None, min has to be 0 or more
        '''
        #min and max precision from 0 to 10
        min_prec = random.randint(0, 10)
        if min_prec == 10:
            max_prec = None
        else:
            #randomly assign no second precision
            max_prec_available = random.randint(0,100)
            if max_prec_available > 50:
                max_prec = None
            else:
                max_prec = random.randint(min_prec+1,10)

        return (min_prec, max_prec)

    def _getTestValue(self, min_num, max_num):
        ''' get a random test value to test against the min and max and precision values
        will return the base value and precision attached
        '''

        #generate test value base
        #only single match no max value
        if max_num is None:
            single_match = random.randint(0,100)
            if single_match > 50: #50 percent perfect base match
                base = min_num
            else:
                #give 25 percent chance to make match
                base_hit_zone = min_num
                base = random.randint(base_hit_zone-2, base_hit_zone+2)
        else: #theres possible range
            base = random.randint(min_num, max_num)

        #generate test value precision
        p_start = random.randint(0, 10)
        if p_start == 10:
            p_end = None
        else:
            #randomly assign no second precision
            end_prec_available = random.randint(0,100)
            if end_prec_available > 50:
                p_end = None
            else:
                p_end = random.randint(p_start+1,10)
        
        #verify precision will be added
        try:
            if p_start > 0:
                precision_exists = True
            elif p_end > 0:
                #maybe end None with start at 0
                precision_exists = True
            else:
                #both zero
                precision_exists = False
        except TypeError:
            #no start precision and end was None
            precision_exists = False
        
        #create the precision and add to base
        if precision_exists:
            precision = '.'
            #start precision
            for i in range(p_start):
                num = random.randint(0, 9)
                precision += str(num)
            #end precision
            if p_end: #not None
                for i in range(p_end-p_start):
                    num = random.randint(0, 9)
                    precision += str(num)

            #combine base and precision
            base += float(precision)

        return base


    def standardMode(self):

        self.tests = list()

        #BRYCE TESTS --------------------------------------------------------
        # start, end, precision_start, precision_end, test value, assert pass/fail
        # 0 percision
        self.tests.append((-5, 12, 0, None, int(str(random.randint(-5, 12))), True))
        self.tests.append((-7862, -3, 0, None, int(str(random.randint(-7862, -3))), True))
        self.tests.append((-7862, -3, 0, None, float(str(random.randint(-7862, -3)) + ".1"), False))

        # start percision = 0
        self.tests.append((0, 9, 0, 1, 9, True))
        self.tests.append((2, 767, 0, 7, 767.1234567, True))
        self.tests.append((26, 72945, 0, 2, random.randint(26, 72945), True))
        self.tests.append((-9978436, 2015033, 0, 4, \
            float(str(random.randint(-9978436, 2015033)) + ".101"), True))
        self.tests.append((-234, -65, 0, 1, float(str(random.randint(-233, -65)) + ".11"), False))

        # start percision > 0
        self.tests.append((0, 9, 1, 4, 9, False))
        self.tests.append((5, 87, 1, 3, 36.2355, False))
        self.tests.append((26, 72945, 1, 2, float(str(random.randint(26, 72944)) + "." \
            + str(random.randint(0, 99))), True))
        self.tests.append((-12345, 54321, 1, 4, float(str(random.randint(-12345, 54321)) \
            + "." + str(random.randint(0, 9999))), True))
        self.tests.append((-29, -20, 1, 1, float(str(random.randint(-29, -20)) + "." \
            + str(random.randint(0, 9))), False))
        self.tests.append((-25000329, -25000320, 2, 4, \
            float(str(random.randint(-25000329, -25000320)) + "." + str(random.randint(10, 9999))), True))
        self.tests.append((-25000329, -15000320, 3, 5, \
            float(str(random.randint(-25000329, -15000320)) + "." + str(random.randint(100, 99999))), True))

        # below 0 -------------------------------------------------------
        # base no prec ----------------------------
        #pass
        self.tests.append((-1234567, -349, 0, None, -1234531, True))
        self.tests.append((-1234567, -349, 0, None, -1234567, True))
        self.tests.append((-1234567, -349, 0, None, -349, True))
        self.tests.append((-1234567, -349, 0, None, -350, True))
        #fail
        self.tests.append((-1234567, -349, 0, None, -1234568, False))
        self.tests.append((-1234567, -349, 0, None, -1234582, False))
        self.tests.append((-1234567, -349, 0, None, -348, False))
        self.tests.append((-1234567, -349, 0, None, -339, False))
        # w precision ----------------------------------
        #pass: pass base and pass precision
        self.tests.append((-1234567, -349, 1, 5, -1234531.1, True))
        self.tests.append((-1234567, -349, 1, 5, -1234531.12345, True))
        self.tests.append((-1234567, -349, 1, 5, -1234566.9, True))
        self.tests.append((-1234567, -349, 1, 5, -1234566.98765, True))
        self.tests.append((-1234567, -349, 3, 4, -349.123, True))
        self.tests.append((-1234567, -349, 3, 4, -349.1234, True))
        self.tests.append((-1234567, -349, 0, 2, -350, True))
        self.tests.append((-1234567, -349, 0, 2, -350.93, True))
        self.tests.append((-1234567, -489, 3, 4, -490.123, True))
        self.tests.append((-1234567, -489, 3, 4, -490.124, True))
        #fail: fail base w pass precision
        self.tests.append((-1234567, -349, 1, 2, -1234568.12, False))
        self.tests.append((-1234567, -349, 3, 4, -1234582.1234, False))
        self.tests.append((-1234567, -349, 0, 2, -348.12, False))
        self.tests.append((-1234567, -349, 9, 10, -339.123456789, False))
        #fail: pass base and fail precision
        self.tests.append((-1234567, -349, 1, 5, -1234531, False))
        self.tests.append((-1234567, -349, 1, 5, -1234531.123456, False))
        self.tests.append((-1234567, -349, 1, 5, -1234567, False))
        self.tests.append((-1234567, -349, 1, 5, -1234567.987651, False))
        self.tests.append((-1234567, -349, 3, 4, -349.12, False))
        self.tests.append((-1234567, -349, 3, 4, -349.12345, False))
        self.tests.append((-1234567, -349, 0, 2, -330.123, False))
        self.tests.append((-1234567, -349, 1, 2, -330, False))
        self.tests.append((-1234567, -312, 3, 4, -312.12345, False))
        self.tests.append((-1234567, -312, 3, 4, -312.123456, False))
        self.tests.append((-1234567, -312, 3, 4, -312.123456789, False))
        self.tests.append((-1234567, -489, 3, 4, -490.123456, False))
        self.tests.append((-1234567, -489, 3, 4, -490.12345, False))

        # below and 0 -------------------------------------------------------
        # base no prec ----------------------------
        #pass base
        self.tests.append((-1234567, 0, 0, None, 0, True))
        self.tests.append((-1234560, 0, 0, None, 0, True))
        self.tests.append((-100, 0, 0, None, 0, True))
        self.tests.append((-1234567, 0, 0, None, -1234560, True))
        self.tests.append((-1234567, 0, 0, None, -12345, True))
        self.tests.append((-1234567, 0, 0, None, -100000, True))
        self.tests.append((-1234567, 0, 0, None, -1234567, True))
        #fail base
        self.tests.append((-1234567, 0, 0, None, 1, False))
        self.tests.append((-1234, 0, 0, None, 9, False))
        self.tests.append((-1234567, 0, 0, None, 0., False))
        self.tests.append((-1234567, 0, 0, None, 9, False))
        self.tests.append((-1234567, 0, 0, None, -1234568, False))
        self.tests.append((-1234567, 0, 0, None, -12345678, False))
        self.tests.append((-1234567, 0, 0, None, 1234567, False))
        # w precision ----------------------------------
        #pass: pass base and pass precision
        self.tests.append((-1234567, 0, 0, 1, 0.0, True))
        self.tests.append((-1234567, 0, 0, 4, 0.1234, True))
        self.tests.append((-1234567, 0, 0, 2, 0.00, True))
        self.tests.append((-1234567, 0, 1, 2, -450.1, True))
        self.tests.append((-1234567, 0, 1, 2, -450.1, True))
        self.tests.append((-1234567, 0, 1, 4, -451.123, True))
        self.tests.append((-127, 0, 2, 4, -25.12, True))
        self.tests.append((-127, 0, 2, 4, -25.1234, True))
        self.tests.append((-127, 0, 3, 4, -25.123, True))
        self.tests.append((-987654321, 0, 2, 4, -87654321.234, True))
        self.tests.append((-987654321, 0, 3, 4, -87654321.234, True))
        self.tests.append((-987654321, 0, 3, 6, -87654321.2345, True))
        #fail: fail base w pass precision
        self.tests.append((-1234567, 0, 0, 1, 1.0, False))
        self.tests.append((-1234567, 0, 0, 2, 1.12, False))
        self.tests.append((-1234, 0, 0, 3, 3.123, False))
        self.tests.append((-1234567, 0, 1, 1, 1234.1, False))
        self.tests.append((-1234567, 0, 1, 2, 9.12, False))
        self.tests.append((-1234567, 0, 1, 5, -1234568.12345, False))
        self.tests.append((-1234567, 0, 2, 4, -12345678.1234, False))
        self.tests.append((-1234567, 0, 3, 3, 1234567.123, False))
        #fail: pass base and fail precision
        self.tests.append((-1234567, 0, 2, 4, 0.0, False))
        self.tests.append((-1234567, 0, 0, 3, 0.1234, False))
        self.tests.append((-1234567, 0, 1, 1, 0.001, False))
        self.tests.append((-1234567, 0, 2, 2, -450.1, False))
        self.tests.append((-1234567, 0, 2, 3, -450.1, False))
        self.tests.append((-1234567, 0, 1, 1, -451.123, False))
        self.tests.append((-127, 0, 3, 3, -25.12, False))
        self.tests.append((-127, 0, 0, 0, -25.1234, False))
        self.tests.append((-127, 0, 0, 1, -25.123, False))
        self.tests.append((-987654321, 0, 1, 2, -87654321.234, False))
        self.tests.append((-987654321, 0, 4, 4, -87654321.234, False))
        self.tests.append((-987654321, 0, 7, 8, -87654321.2345, False))

        # below and above 0 -------------------------------------------------------
        # base no prec ----------------------------
        #pass base
        self.tests.append((-1234567, 1, 0, None, 0, True))
        self.tests.append((-1234567, 1, 0, None, 1, True))
        self.tests.append((-1234560, 10, 0, None, -1234560, True))
        self.tests.append((-100, 100, 0, None, 0, True))
        self.tests.append((-1234567, 1234, 0, None, 1234, True))
        self.tests.append((-1234567, 123456, 0, None, -12345, True))
        self.tests.append((-1234567, 99921, 0, None, -1234567, True))
        self.tests.append((-1234567, 54321, 0, None, 54321, True))
        #fail base
        self.tests.append((-1234567, 1, 0, 0, 2, False))
        self.tests.append((-1234, 1, 0, 0, -1235, False))
        self.tests.append((-1234567, 10, 0, 0, 123, False))
        self.tests.append((-1234567, 110, 0, 0, 999, False))
        self.tests.append((-1234567, 1234, 0, 0, -12345618, False))
        self.tests.append((-1234567, 123456, 0, 0, -123456278, False))
        self.tests.append((-1234567, 54321, 0, 0, 444567, False))
        # w precision ----------------------------------
        # pass: pass base and pass precision
        self.tests.append((-1234567, 1, 0, 1, 1.0, True))
        self.tests.append((-1234567, 100, 0, 4, 100.1234, True))
        self.tests.append((-1234567, 12345, 0, 2, 1234.00, True))
        self.tests.append((-1234567, 123, 1, 2, -450.12, True))
        self.tests.append((-1234567, 4532, 1, None, 450.1, True))
        self.tests.append((-1234567, 96532, 1, 4, 4451.123, True))
        self.tests.append((-127, 127, 2, 4, -25.12, True))
        self.tests.append((-127, 129, 2, 4, 25.1234, True))
        self.tests.append((-127, 2222, 3, 4, 925.123, True))
        self.tests.append((-987654321, 98765432, 2, 4, -87654321.234, True))
        self.tests.append((-987654321, 9999999, 3, 4, 87654.234, True))
        self.tests.append((-987654321, 1, 3, 6, -87654321.2345, True))
        #fail: fail base w pass precision
        self.tests.append((-1234567, 1, 0, 1, 2.0, False))
        self.tests.append((-1234567, 100, 0, 2, 101.12, False))
        self.tests.append((-1234, 1234, 0, 3, 1235.123, False))
        self.tests.append((-1234567, 1234567, 1, 1, 12345678.1, False))
        self.tests.append((-1234567, 1234567, 1, 2, 99999999.12, False))
        self.tests.append((-1234567, 12345678, 1, 5, -12345678.12345, False))
        self.tests.append((-1234567, 1234, 2, 4, 1235.1234, False))
        self.tests.append((-1234567, 123456, 3, 3, 1234577.123, False))
        #fail: pass base and fail precision
        self.tests.append((-1234567, 1, 2, 4, 1.0, False))
        self.tests.append((-1234567, 100, 0, 3, 100.1234, False))
        self.tests.append((-1234567, 1234, 1, 1, 1235.001, False))
        self.tests.append((-1234567, 12345, 2, 2, -450.1, False))
        self.tests.append((-1234567, 1234567, 2, 3, -450.1, False))
        self.tests.append((-1234567, 1234567, 1, 1, -451.123, False))
        self.tests.append((-127, 123, 3, 3, -25.12, False))
        self.tests.append((-127, 127, 0, 0, -25.1234, False))
        self.tests.append((-127, 12345, 0, 1, -25.123, False))
        self.tests.append((-987654321, 54321, 1, 2, -87654321.234, False))
        self.tests.append((-987654321, 9876543, 4, 4, -87654321.234, False))
        self.tests.append((-987654321, 987654321, 7, 8, -87654321.2345, False))

        for index, test in enumerate(self.tests):
            self.runTest(index, test)
        

    def runTest(self, index, test):

        test_data = test
        start, end, precision_1, precision_2, test, pass_fail = \
            test[0], test[1], test[2], test[3], test[4], test[5]

        regexes = self.generator.getRegexes(\
            start, end, precision_1, precision_2)

        matched = False
        for regex in regexes:
            # print(regex)
            match = re.fullmatch(regex, str(test))
            if match: # only need one regex to match our test
                matched = True
                break
        # notify output was not expected
        if matched != pass_fail:
            print('-------- FAILED TEST --------', index)
            print(test_data, '\n')
        else:
            print('passed test --------')
        #     print(test_data, '\n')


def testIsolation():
    #------------ testing class in isolation
    #test errors min and max base
    min_n, max_n = -12, None
    is_error = NumberRangeRegexGenerator.isNumberRangeParamError(min_n, max_n)
    print(is_error)

    #test errors precision
    min_p, max_p = 2, 3
    is_error = NumberRangeRegexGenerator.isPrecisionParamError(min_p, max_p)
    print(is_error)

    # get precision regular expression
    fixed_precision = 4
    variable_precision = None
    p = NumberRangeRegexGenerator.getPrecisionRegex(fixed_precision, variable_precision)
    print(p)

def testRangeRegexesReturned():
    def outputRegexes(regexes):
        for regex in regexes:
            print(regex)
    gen = NumberRangeRegexGenerator()

    n1, n2, p1, p2 = -98, 92345, 0, None
    regexes = gen.getRegexes(n1, n2, p1, p2)
    outputRegexes(regexes)

    n1, n2, p1, p2 = (-5, 12, 0, None)

# testIsolation()
# testRangeRegexesReturned()
# tester = RegexTester(beast_mode=True)
tester = RegexTester(beast_mode=False)

