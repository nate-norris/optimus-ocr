import sqlite3

class OptimusDB():
    ######################################################
    # access to SQLite3 database
    # database contains Table, associated table columns,
    #   datatypes and their associated regular expressions
    #   columns association to a given datatype
    ######################################################

    def __init__(self):

        self.conn = sqlite3.connect('Optimus.db', check_same_thread=False) #connect to DB
        self.conn.execute("PRAGMA foreign_keys = 1") #enable foreign keys
        self.c = self.conn.cursor() #handles db events
        self._createTables()

    # DATATBASE  ---------------------------------------------------------------------
    def _createTables(self):

        # table   table_description TEXT)''')
        self.c.execute('''CREATE TABLE IF NOT EXISTS OPTIMUS_TABLE ( \
            table_ID INTEGER PRIMARY KEY, \
            table_name varchar(40) UNIQUE, \
            table_description TEXT)''')
        self.conn.commit()

        #columns
        self.c.execute('''CREATE TABLE IF NOT EXISTS OPTIMUS_COLUMN ( \
            column_ID INTEGER PRIMARY KEY, \
            column_name varchar(40), \
            table_ID INTEGER, \
            datatype_ID INTEGER, \
            FOREIGN KEY (table_ID) REFERENCES OPTIMUS_TABLE (table_ID), \
            FOREIGN KEY (datatype_ID) REFERENCES DATATYPE (datatype_ID))''')
        self.conn.commit()

        #data types
        self.c.execute('''CREATE TABLE IF NOT EXISTS DATATYPE ( \
            datatype_ID INTEGER PRIMARY KEY, \
            datatype_name varchar(40) UNIQUE, \
            datatype_description TEXT, \
            datatype_referenced BOOLEAN DEFAULT 1)''')
        self.conn.commit()
        
        #individual regular expressions
        self.c.execute('''CREATE TABLE IF NOT EXISTS REGEX ( \
            regex_ID INTEGER PRIMARY KEY, \
            regex TEXT)''')
        self.conn.commit()

        #datatype to multiple regular expressions
        self.c.execute('''CREATE TABLE IF NOT EXISTS DATATYPE_REGEXES ( \
            datatype_to_regex_ID INTEGER PRIMARY KEY, \
            datatype_ID INTEGER, \
            regex_ID INTEGER, \
            FOREIGN KEY (datatype_ID) REFERENCES DATATYPE (datatype_ID), \
            FOREIGN KEY (regex_ID) REFERENCES REGEX (regex_ID))''')
        self.conn.commit()

        #extraction
        self.c.execute('''CREATE TABLE IF NOT EXISTS EXTRACTION ( \
            extraction_ID INTEGER PRIMARY KEY, \
            extraction_name varchar(40) UNIQUE, \
            extraction_description TEXT, \
            table_ID INTEGER, \
            FOREIGN KEY (table_ID) REFERENCES OPTIMUS_TABLE (table_ID))''')
        self.conn.commit()

        #extraction to multiple extraction pages
        # up_left and low_right created from largest possible ocr points found
        # based off original image
        self.c.execute('''CREATE TABLE IF NOT EXISTS EXTRACTION_PAGES ( \
            page_ID INTEGER PRIMARY KEY, \
            page_name varchar(40), \
            extraction_ID INTEGER, \
            FOREIGN KEY (extraction_ID) REFERENCES EXTRACTION (extraction_ID))''')
        self.conn.commit()

        # word boundaries inside a provided page, based off original image
        self.c.execute('''CREATE TABLE IF NOT EXISTS PAGE_WORD_BOUNDARIES ( \
            page_word_ID INTEGER PRIMARY KEY, \
            x1 INTEGER, \
            y1 INTEGER, \
            x2 INTEGER, \
            y2 INTEGER, \
            row_inserted INTEGER, \
            column_ID_match INTEGER, \
            page_ID INTEGER, \
            FOREIGN KEY (column_ID_match) REFERENCES OPTIMUS_COLUMN (column_ID), \
            FOREIGN KEY (page_ID) REFERENCES EXTRACTION_PAGES (page_ID))''')
        self.conn.commit()

        #page uniqueness
        self.c.execute('''CREATE TABLE IF NOT EXISTS PAGE_BLOCK_BOUNDARIES ( \
            page_block_ID INTEGER PRIMARY KEY, \
            block_ID varchar(20), \
            x1 INTEGER, \
            y1 INTEGER, \
            x2 INTEGER, \
            y2 INTEGER, \
            page_ID INTEGER, \
            FOREIGN KEY (page_ID) REFERENCES EXTRACTION_PAGES (page_ID))''')
        self.conn.commit()

    #on quite button selected
    def closeConnection(self):
        self.c.close()
        self.conn.close()

    # CREATE  ---------------------------------------------------------------------

    ### TABLE CREATION ---------------------------
    def newTable(self, table_name, table_description, columns_to_datatypes):
        ''' insert a new column and its associated columns
        Param:
            table_name - (string) the unique table name
            table_description - (string) user description of the table
            columns_to_datatypes - (dict)
                key: column name, value: the selected datatype or None
        '''
        
        #insert a new table
        table_id = self._insertTable(table_name, table_description)
        #insert each column associated to table
        if table_id is not None:
            for col, dt in columns_to_datatypes.items():
                #datatype associated to column
                if dt != None:
                    dt = self._getDatatypeID(dt)

                self._insertColumn(col, table_id, dt)

    def tableNameExists(self, name):
        ''' does the specified unique table name already exist
        Return True if it exists, False otherwise
        '''
        binding = (name, )
        sql = ''' SELECT EXISTS(SELECT 1 FROM OPTIMUS_TABLE WHERE table_name = ?) '''
        cursor = self.c.execute(sql, binding)

        return True if cursor.fetchone()[0] == 1 else False

    def recommendedTableName(self):
        ''' return a recommended table name based off number of table entries 
        Returns: (string) TABLE_[table entries + 1]
        '''
        #last table id
        sql = ''' SELECT table_ID FROM OPTIMUS_TABLE ORDER BY table_ID DESC LIMIT 1 '''
        cursor = self.c.execute(sql)
        #return table string
        try:
            next_id = int(cursor.fetchone()[0]) + 1
            return 'TABLE_'+str(next_id)
        except Exception:
            return 'TABLE_1'

    def _insertTable(self, table_name, table_description):
        ''' insert a new table
        Param:
            table_name - the unique table name
            table_description - user description of the table
        Returns:
            (int) the row id of inserted table
        '''
        binding = (table_name, table_description)
        try:
            #insert new table
            self.c.execute('INSERT INTO OPTIMUS_TABLE VALUES (NULL,?, ?)', binding)
            self.conn.commit()
            #get last datatype inserted
            sql = ''' SELECT table_ID FROM OPTIMUS_TABLE ORDER BY table_ID DESC LIMIT 1 '''
            last = self.c.execute(sql).fetchone()[0]
            return last
        except (sqlite3.OperationalError):
            return None

    def _insertColumn(self, column_name, table_id, datatype_id):
        ''' insert a new column for a given table
        Param:
            column_name - column name, only unique for a given table
            table_id - the table the column is associated to
            datatype_id - (int) the datatype associated to column
        Return None on failure
        '''
        binding = (column_name, table_id, datatype_id)
        try:
            #insert new column
            statement = 'INSERT INTO OPTIMUS_COLUMN VALUES (NULL,?,?,?)'
            self.c.execute(statement, binding)
            self.conn.commit()
        except (sqlite3.OperationalError):
            return None

    ### DATATYPE CREATION ---------------------------

    def newDatatype(self, name, description, regexes):
        ''' insert a new datatype and its' associated regular expressions
        Param:
            name - the unique datatype name
            description - user description of the datatype
            regexes - list of regex strings associated to datatype
        '''
        #insert datatype
        datatype_id = self._insertDatatype(name, description)
        if datatype_id is None:
            return None
        
        #insert regular expressions
        regex_ids = list()
        for regex in regexes:
            regex_id = self._insertRegex(regex)
            if regex_id != None:
                regex_ids.append(regex_id)
        
        #bind regular expression to datatype
        for regex_id in regex_ids:
            self._insertDatatypeRegexes(datatype_id, regex_id)
    
    def datatypeNameExists(self, name):
        ''' does the specified unique datatype name already exist
        Return True if it exists, False otherwise
        '''
        binding = (name, )
        sql = ''' SELECT EXISTS(SELECT 1 FROM DATATYPE WHERE datatype_name = ?) '''
        cursor = self.c.execute(sql, binding)

        return True if cursor.fetchone()[0] == 1 else False

    def recommendedDatatypeName(self):
        ''' return a recommended datatype name based off number of column entries 
        Returns: string with standard naming "DATATYPE_INDEX" '''
        #last datatype
        sql = ''' SELECT datatype_ID FROM DATATYPE ORDER BY datatype_ID DESC LIMIT 1 '''
        cursor = self.c.execute(sql)
        #return datatype string
        try:
            next_id = int(cursor.fetchone()[0]) + 1
            return 'DATATYPE_'+str(next_id)
        except Exception:
            return 'DATATYPE_1'

    def _insertDatatype(self, name, description):
        ''' insert an individual datatype
        Param:
            name - the unique datatype name
            description - user description of the datatype
        '''
        
        binding = (name, description, 1)
        #basic entry with description get the datatype id
        try:
            #insert new datatype
            self.c.execute('INSERT INTO DATATYPE VALUES (NULL,?, ?, ?)', binding)
            self.conn.commit()
            #get last datatype inserted
            sql = ''' SELECT datatype_ID FROM DATATYPE ORDER BY datatype_ID DESC LIMIT 1 '''
            last_datatype = self.c.execute(sql).fetchone()[0]
            return last_datatype
        except (sqlite3.OperationalError):
            return None

    def _insertRegex(self, regex):
        ''' insert an individual regular expression
        Param:
            regex - (string) regular expression
        Return:
            the id of the regular expression inserted into REGEX on success
            None on failure
        '''
        binding = (regex, )
        try:
            self.c.execute('INSERT INTO REGEX VALUES (NULL,?)', binding)
            self.conn.commit()
            sql = ''' SELECT regex_ID FROM REGEX ORDER BY regex_ID DESC LIMIT 1 '''
            cursor = self.c.execute(sql)
            last = cursor.fetchone()[0]
            return last
        except (sqlite3.OperationalError):
            return None

    def _insertDatatypeRegexes(self, datatype_id, regex_id):
        ''' interim datatype to regular expression table 
        Param: 
            datatype_id - datatype to be associated
            regex_id -regular expression ID bound to datatype
        Returns: True on success, False on failure
        '''
        binding = (datatype_id, regex_id)
        try:
            self.c.execute('INSERT INTO DATATYPE_REGEXES VALUES (NULL,?, ?)', binding)
            self.conn.commit()
            return True
        except (sqlite3.OperationalError):
            return False
            
    ### EXTRACTION CREATION ---------------------------

    def newExtraction(self, extraction_name, extraction_description, table_id, pages):
        ''' insert a new column and its associated columns
        Param:
            extraction_name - (str) the unique extraction name
            extraction_description - (str) user description of the table
            table_id - (int) of associated table
            pages - (list) of (str) page names
        '''
        def insertExtraction(extraction_name, extraction_description, table_id):
            ''' insert a new table
            Param:
                extraction_name - (str) the unique extraction name
                extraction_description - (str) user description of the table
                table_id - (int) of associated table
            Returns:
                (int) the row id of inserted extraction
            '''
            binding = (extraction_name, extraction_description, table_id)
            try:
                #insert new table
                self.c.execute('INSERT INTO EXTRACTION VALUES (NULL,?, ?, ?)', binding)
                self.conn.commit()
                #get last datatype inserted
                sql = ''' SELECT extraction_ID FROM EXTRACTION ORDER BY extraction_ID DESC LIMIT 1 '''
                last = self.c.execute(sql).fetchone()[0]
                return last
            except (sqlite3.OperationalError):
                return None
        
        #insert new extraction
        extraction_id = insertExtraction(extraction_name, extraction_description, table_id)
        #insert each column associated to table
        if extraction_id is not None:
            for page in pages:
                self.insertExtractionPage(page, extraction_id)

    def insertExtractionPage(self, page_name, extraction_id):
        ''' insert a new page for a given extraction
        Param:
            page_name - column name, only unique for a given table
            extraction_id - (int) the Extraction associated to page
        Return None on failure
        '''
        binding = (page_name, extraction_id)
        
        #insert new column
        statement = ''' INSERT INTO EXTRACTION_PAGES \
            (page_ID, page_name, extraction_ID) VALUES (NULL, ?, ?) '''
        self.c.execute(statement, binding)
        self.conn.commit()

    def extractionNameExists(self, name):
        ''' does the specified unique extraction name already exist
        Param: name - (str) extraction name
        Return: True if it exists, False otherwise
        '''
        binding = (name, )
        sql = ''' SELECT EXISTS(SELECT 1 FROM EXTRACTION WHERE extraction_name = ?) '''
        cursor = self.c.execute(sql, binding)

        return True if cursor.fetchone()[0] == 1 else False

    def recommendedExtractionName(self):
        ''' return a recommended extraction name based off number of current entries 
        Returns: (str) with standard naming "EXTRACTION_INDEX" 
        '''
        #last datatype
        sql = ''' SELECT extraction_ID FROM EXTRACTION ORDER BY extraction_ID DESC LIMIT 1 '''
        cursor = self.c.execute(sql)
        #return datatype string
        try:
            next_id = int(cursor.fetchone()[0]) + 1
            return 'EXTRACTION_'+str(next_id)
        except Exception:
            return 'EXTRACTION_1'

    def getPageBoundaryIdAtInsertion(self, row, column, extraction_id):
        ''' get the page boundary by the point of insertion
        Param:
            row - (int) row inserted
            column - (int) column id inserted (database id)
            extraction_id - (int) search all page options for a match in extraction
        Returns:
            (int) boundary id on success
            (None) if no insertion at location
        '''
        p_ids = self.getExtractionPageIDs(extraction_id)
        if len(p_ids)  == 0: #return if no extraction
            return None

        sql = 'SELECT page_word_ID FROM PAGE_WORD_BOUNDARIES WHERE row_inserted = ? AND column_ID_match = ?'
        sql += ' AND ('
        for p_id in p_ids:
            sql += 'page_ID = ' + str(p_id)
            if p_id != p_ids[-1]:
                sql += ' OR '
            else:
                sql += ')'

        binding = (row, column)
        pw_id = self.c.execute(sql, binding).fetchone()
        if pw_id is not None:
            pw_id = pw_id[0]
        return pw_id #page word id is None
    
    def insertExtractionPageBoundaries(self, x1, y1, x2, y2, row, column, page_id):
        ''' insert a new or overwriting boundary 
        Param:
            x1, y1, x2, y2 - (int) boundary box location of extracted word
            row - (int) gui row, not pandas dataframe row
            column - (int) unique column id for database (not index in dataframe)
            page_id - (int) page id where boundaries are assigned to
        '''
        extraction_id = self.getExtractionIDByPageID(page_id)
        pw_id = self.getPageBoundaryIdAtInsertion(row, column, extraction_id)

        if pw_id is None:
            binding = (x1, y1, x2, y2, row, column, page_id)
            statement = ''' INSERT INTO PAGE_WORD_BOUNDARIES VALUES (null, ?, ?, ?, ?, ?, ?, ?) '''
        else:
            binding = (x1, y1, x2, y2, row, column, page_id, pw_id)
            statement = ''' UPDATE PAGE_WORD_BOUNDARIES
                SET x1 = ?, y1 = ?, x2 = ?, y2 = ?, row_inserted = ?, column_ID_match = ?, page_ID = ?
                WHERE page_word_ID = ? '''
        #insert page boundary
        self.c.execute(statement, binding)
        self.conn.commit()

    def insertExtractionPageBlock(self, page_id, block_id, x1, y1, x2, y2):
        ''' insert block data associated to an extractions page
        Param:
            page_id - (int) unique page id
            block_id - (str) block key Block object
            x1, y1, x2, y2 - (int) boundary pixel for Block
        '''
        binding = (block_id, x1, y1, x2, y2, page_id)
        statement = ''' INSERT INTO PAGE_BLOCK_BOUNDARIES VALUES (NULL, ?, ?, ?, ?, ?, ?) '''
        #insert block boundary
        self.c.execute(statement, binding)
        self.conn.commit()

    # READ  ---------------------------------------------------------------------

    ### TABLE READ  ---------------------------
    def getTableInfo(self, table_id):
        ''' get table name and description for table
        Param: table_id - (int)
        '''
        binding = (table_id, )
        sql = ''' SELECT table_name, table_description FROM OPTIMUS_TABLE WHERE table_id = ? '''
        cursor = self.c.execute(sql, binding)
        return cursor.fetchone()

    def getTableID(self, table_name):
        ''' get the ID associated to a table name
        Param: table_name - unique name
        Return:
            (int) id associated to table
        '''
        binding = (table_name, )
        sql = ''' SELECT table_ID FROM OPTIMUS_TABLE WHERE table_name = ? '''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0] #id

    def getTableDescription(self, table_id):
        ''' get the description associated to a table id
        Param: table_id - (int)
        Return:
            (string)
        '''
        binding = (table_id, )
        sql = ''' SELECT table_description FROM OPTIMUS_TABLE WHERE table_id = ? '''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0] #description

    def getTableDataByTableID(self, table_id):
        ''' return all table data that is associated to a table id
        Param:
            table_id - (int)
        Return:
            (tuple of lists) each list contains a columns data in the data ...
                [column_id, column_name, datatype_id, regular expressions (list), datatype_name]
        '''
        #basic column data
        column_data = self.getColumnDataByTableID(table_id)

        #regular expression data
        for column in column_data:
            
            datatype_id = column[2]
            #add regular expression
            reg_ids = self._getRegexIDsByDatatype(datatype_id)
            regs = list()
            for reg_id in reg_ids:
                regs.append(self._getRegexByID(reg_id))
            column.append(regs)

            if datatype_id:
                column.append(self.getDatatypeInfo(datatype_id)[0]) #datatype name
            else:
                column.append(None)

        return column_data

    def getTableNames(self):
        ''' get all table names in OPTIMUS_TABLE
        Return: 
            (list) of table names
        '''
        sql = ''' SELECT table_name from OPTIMUS_TABLE ORDER BY table_id ASC '''
        cursor = self.c.execute(sql)
        names = [x[0] for x in cursor.fetchall()]

        return names

    def getColumnDataByTableID(self, table_id):
        ''' return all columns data that is associated to a table id
        Param:
            table_id - (int)
        Return:
            (tuple of lists) containing column_id, column_name, datatype_id
        '''
        binding = (table_id, )
        sql = ''' SELECT column_id, column_name, datatype_id \
            FROM OPTIMUS_COLUMN WHERE table_ID = ? ORDER BY column_ID ASC '''
        cursor = self.c.execute(sql, binding)

        #convert each row to list for easy modification
        column_data = list()
        for row in cursor.fetchall():
            column_data.append(list(row))

        return tuple(column_data)

    def getColumnIDByTableID(self, table_id):
        ''' return all columns ids that are associated to a table id
        Param:
            table_id - (int)
        Return:
            (tuple) column ids
        '''
        binding = (table_id, )
        sql = ''' SELECT column_id FROM OPTIMUS_COLUMN WHERE table_ID = ? ORDER BY column_ID ASC '''
        cursor = self.c.execute(sql, binding)
        columns = tuple([x[0] for x in cursor.fetchall()])
        return columns

    def getColumnNamesByTableID(self, table_id):
        ''' return all columns that are associated to a table id
        Param:
            table_id - (int)
        Return:
            (tuple) column names
        '''
        binding = (table_id, )
        sql = ''' SELECT column_name FROM OPTIMUS_COLUMN WHERE table_ID = ? ORDER BY column_ID ASC '''
        cursor = self.c.execute(sql, binding)
        columns = tuple([x[0] for x in cursor.fetchall()])
        return columns

    def getColumnsByTableName(self, table_name):
        ''' return a list of column_names associated to a unique
        table name
        Param: 
            table_name (str) - unique name for table
        Return: 
            (list) of columns names
        '''
        t_id = self.getTableID(table_name)
        # column_names = self.getColumnNamesByTableID(t_id)
        binding = (t_id, )
        sql = ''' SELECT column_name FROM OPTIMUS_COLUMN WHERE table_ID = ? ORDER BY table_ID ASC '''
        cursor = self.c.execute(sql, binding)

        # return column_names
        return cursor.fetchall()

    ### DATATYPE READ  ---------------------------
    def getDatatypeInfo(self, datatype_id):
        ''' get datatype name, description, referenced
        Return:
            (tuple)
                name, description, referenced
        '''
        binding = (datatype_id, )
        sql = ''' SELECT datatype_name, datatype_description, datatype_referenced
            FROM DATATYPE WHERE datatype_ID = ? '''
        cursor = self.c.execute(sql, binding)
        return cursor.fetchone()
        
    def getAllDatatypes(self, referenced=False):
        ''' get all datatypes in DATATYPE table
        Return: 
            (dict) key: datatype_id, value: (unique name, description)
        '''
        if referenced == True:
             sql = ''' SELECT * FROM DATATYPE WHERE datatype_referenced = 1 ORDER BY datatype_ID ASC '''
        else:
            sql = ''' SELECT * FROM DATATYPE ORDER BY datatype_ID ASC '''
        cursor = self.c.execute(sql)

        datatypes = dict()
        records = cursor.fetchall()
        for row in records:
            datatypes[row[0]] = (row[1], row[2])

        return datatypes

    def getDatatypeNameByTableColumn(self, table_name, column_name):
        ''' get the datatype associated to a specific column in a table
        Param:
            table_name - (string) unique table name
            column_name - (string) column in table
        Return
            (string) datatype_name associated to column
        '''
        binding = (table_name, column_name)
        sql = ''' SELECT datatype_name FROM DATATYPE dat \
            LEFT OUTER JOIN OPTIMUS_COLUMN col ON col.datatype_id = dat.datatype_id
            LEFT OUTER JOIN OPTIMUS_TABLE tab ON tab.table_id = col.table_id
            WHERE tab.table_name = ? AND col.column_name = ? '''
        cursor = self.c.execute(sql, binding)

        try:
            return cursor.fetchone()[0] #datatype name
        except TypeError:
            return None #no datatype assigned to column


    def getRegexesByDatatype(self, datatype_name):
        ''' return a list of regular expressions associated to a unique
        datatype name
        Param: 
            datatype_name (str) - unique name for datatype
        Return: 
            tuple (datatype_name, (list) of regex strings)
        '''
        dt_id = self._getDatatypeID(datatype_name)
        regex_ids = self._getRegexIDsByDatatype(dt_id)

        regex_strings = list()
        for regex_id in regex_ids:
            regex_strings.append(self._getRegexByID(regex_id))

        return (datatype_name, regex_strings)
        

    def _getDatatypeID(self, datatype_name):
        ''' get the ID associated to a datatype name
        Param: datatype_name - unique name
        Return:
            (int) id associated to datatype
        '''
        binding = (datatype_name, )
        sql = ''' SELECT datatype_ID FROM DATATYPE WHERE datatype_name = ? '''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0] #id
    
    def _getRegexIDsByDatatype(self, datatype_id):
        ''' get regular expression ids associated to a datatype
        Param: 
            datatype_id - ID associated to datatype
        Returns:
            (list) - regular expression ids
        '''
        binding = (datatype_id, )
        sql = ''' SELECT regex_ID FROM DATATYPE_REGEXES WHERE datatype_ID = ? '''
        cursor = self.c.execute(sql, binding)

        reports = cursor.fetchall()
        regex_ids = list()
        for row in reports:
            regex_ids.append(row[0]) #each regex id

        return regex_ids

    def _getRegexByID(self, regex_id):
        ''' retrieve individual regular expressions by id
        Param:
            regex_id - id of regex
        Return
            (string) of formatted regular expression
        '''

        binding = (regex_id, )
        sql = ''' SELECT regex FROM REGEX WHERE regex_ID = ? '''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0] #id

    ### EXTRACTION READ  ---------------------------
    def getExtractionTopData(self):
        ''' receive high level extraction data (doesnt include boundary boxes)
        Returns:
            (dict)
                key - (str) unique extraction name for table
                values - in (tuple)
                (str) unique table name
                (int) table id
                (str) description of extraction
                (list) of page names associated to extraction
        '''
        #query results, pages should be optional
        sql = ''' SELECT 
            extraction_name, 
            extraction_description, 
            EXTRACTION.table_ID as table_id, 
            OPTIMUS_TABLE.table_name as table_name,
            EXTRACTION_PAGES.page_name as page_names
            FROM EXTRACTION
            INNER JOIN OPTIMUS_TABLE ON OPTIMUS_TABLE.table_ID = EXTRACTION.table_ID
            LEFT JOIN EXTRACTION_PAGES ON EXTRACTION_PAGES.extraction_ID = EXTRACTION.extraction_ID
            ORDER BY table_id ASC, EXTRACTION.extraction_ID ASC 
            '''
        cursor = self.c.execute(sql)
        records = cursor.fetchall()

        #build extraction data dictionary
        extraction_data = dict()
        pages = list() #each page in extraction
        try:
            name = records[0][0] #first name
            for i, row in enumerate(records): #iterate each extraction entry
                if row[0] == name: #in same extraction
                    data = [row[3], row[2], row[1]] #table name, table id, extraction description
                    if row[4] is not None:
                        pages.append(row[4]) #add page
                
                # check if next row is a different extraction
                try:
                    if records[i+1][0] != name:
                        extraction_data[name] = (data[0], data[1], data[2], pages)
                        name = records[i+1][0]
                        pages = list()
                except IndexError: #last index in row
                    extraction_data[name] = (data[0], data[1], data[2], pages)
                    
            return extraction_data
        except IndexError:
            #no extraction data
            return None

    def getTableExtractionData(self, table_id):
        ''' get data required for selecting extractions to run
        Param:
            table_id - (int)
        Returns
            (tuple) of rows containing all data
        '''
        sql = ''' SELECT
            OPTIMUS_TABLE.table_name as table_name, 
            OPTIMUS_TABLE.table_description as table_description,
            EXTRACTION.extraction_name as extraction_name,
            EXTRACTION.extraction_description as extraction_description,
            EXTRACTION_PAGES.page_ID as page_id,
            EXTRACTION_PAGES.page_name as page_name,
            PAGE_BLOCK_BOUNDARIES.block_ID as block_id,
            PAGE_BLOCK_BOUNDARIES.x1 as block_x1,
            PAGE_BLOCK_BOUNDARIES.y1 as block_y1,
            PAGE_BLOCK_BOUNDARIES.x2 as block_x2,
            PAGE_BLOCK_BOUNDARIES.y2 as block_y2,
            PAGE_WORD_BOUNDARIES.x1 as word_x1,
            PAGE_WORD_BOUNDARIES.y1 as word_y1,
            PAGE_WORD_BOUNDARIES.x2 as word_x2,
            PAGE_WORD_BOUNDARIES.y2 as word_y2,
            PAGE_WORD_BOUNDARIES.row_inserted as row,
            PAGE_WORD_BOUNDARIES.column_ID_match as column
            FROM OPTIMUS_TABLE
            LEFT JOIN EXTRACTION ON EXTRACTION.table_ID = OPTIMUS_TABLE.table_ID
            LEFT JOIN EXTRACTION_PAGES ON EXTRACTION_PAGES.extraction_ID = EXTRACTION.extraction_ID
            LEFT JOIN PAGE_BLOCK_BOUNDARIES ON PAGE_BLOCK_BOUNDARIES.page_ID = EXTRACTION_PAGES.page_ID
            LEFT JOIN OPTIMUS_COLUMN ON OPTIMUS_COLUMN.table_ID = OPTIMUS_TABLE.table_ID
            LEFT JOIN PAGE_WORD_BOUNDARIES ON PAGE_WORD_BOUNDARIES.column_ID_match = OPTIMUS_COLUMN.column_ID
            WHERE OPTIMUS_TABLE.table_ID = ?
            ORDER BY EXTRACTION.extraction_ID ASC 
            '''

        binding = (table_id, )
        cursor = self.c.execute(sql, binding)
        records = cursor.fetchall()
        return records

    def getExtractionID(self, extraction_name):
        ''' get id associated to extraction
        Param:
            extraction_name - (str) unique name
        Returns:
            (int) id of extraction
        '''
        binding = (extraction_name, )
        sql = ''' SELECT extraction_ID FROM EXTRACTION WHERE extraction_name = ? '''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0]

    def getExtractionPageIDs(self, extraction_id):
        ''' get the page ids that are assocated to an extraction
        Param: 
            extraction_id - (int)
        Returns:
            (list) of all page ids
        ''' 
        binding = (extraction_id, )
        sql = ''' SELECT page_ID FROM EXTRACTION_PAGES WHERE extraction_ID = ? '''
        cursor = self.c.execute(sql, binding)

        return [x[0] for x in cursor.fetchall()]

    def getExtractionPageIDByID(self, extraction_id, page_name):
        ''' get the page id that is assocated to an extraction by page name/extraction id
        Param: 
            extraction_id - (int)
            page_name - (str)
        Returns:
            (int) page id
        ''' 
        binding = (extraction_id, page_name)
        sql = ''' SELECT page_ID FROM EXTRACTION_PAGES \
            WHERE extraction_ID = ? AND page_name = ?'''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0]

    def getExtractionIDByPageID(self, page_id):
        binding = (page_id, )
        sql = ''' SELECT extraction_ID FROM EXTRACTION_PAGES WHERE page_ID = ? '''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0]


    def getExtractionPageIDByName(self, extraction_name, page_name):
        ''' get the page id that is assocated to an extraction by page name/extraction anme
        Param: 
            extraction_name - (str)
            page_name - (str)
        Returns:
            (int) page id
        ''' 
        binding = (extraction_name, page_name)
        sql = ''' SELECT page_ID FROM EXTRACTION_PAGES
            INNER JOIN EXTRACTION ON EXTRACTION.extraction_ID = EXTRACTION_PAGES.extraction_ID
            WHERE EXTRACTION.extraction_name = ? AND EXTRACTION_PAGES.page_name = ?
            '''
        cursor = self.c.execute(sql, binding)

        return cursor.fetchone()[0]
    
    def getExtractionPageBlockData(self, page_id):
        ''' get all block data for a specific page
        Param:
            page_id - (int) page id
        Returns:
            (dict) 
                key: block id, 
                value (tuple) (x1, y1, x2, y2)
        '''
        binding = (page_id, )
        sql = ''' SELECT block_ID, x1, y1, x2, y2 FROM PAGE_BLOCK_BOUNDARIES WHERE page_ID = ? \
            ORDER BY block_ID ASC '''
        cursor = self.c.execute(sql, binding)
        rows = cursor.fetchall()

        block_boundaries = dict()
        for row in rows:
            block_boundaries[row[0]] = (row[1], row[2], row[3], row[4])

        return block_boundaries

    def getTableExtractionInfo(self, table_id):
        binding = (table_id, )
        sql = ''' SELECT extraction_ID, extraction_name, extraction_description FROM EXTRACTION WHERE table_ID = ? '''
        cursor = self.c.execute(sql, binding)
        return cursor.fetchall()

    def getExtractionPageInfo(self, extraction_id):
        ''' get the page id and names for all pages in extraction
        Param: 
            extraction_id - (int)
        Returns:
            (list) of page info (tuple)
        ''' 
        binding = (extraction_id, )
        sql = ''' SELECT page_ID, page_name 
            FROM EXTRACTION_PAGES 
            WHERE extraction_ID = ? 
            ORDER BY page_ID ASC
            '''
        cursor = self.c.execute(sql, binding)
        return cursor.fetchall()

    def getPageExtractedWords(self, page_id):
        ''' get the word logged info
        Param: 
            page_id - (int)
        Returns:
            (list) of word boundary boxes and row/col insertion (tuple)
        ''' 
        binding = (page_id, )
        sql = ''' SELECT x1, y1, x2, y2, row_inserted, column_ID_match
            FROM PAGE_WORD_BOUNDARIES
            WHERE page_ID = ?
            ORDER BY page_word_ID ASC
            '''
        cursor = self.c.execute(sql, binding)
        return cursor.fetchall()

    # UPDATE ---------------------------------------------------------------------

    def dereferenceDatatype(self, datatype_id):
        ''' de-referencing of a datatype so it will no longer be available for table creation
        column to datatype binding
        Param:
            datatype_id - (int) datatype_ID of selection in DATATYPES
        '''
        binding = (datatype_id, )
        sql = ''' UPDATE DATATYPE set datatype_referenced = 0 where datatype_ID = ? '''
        self.c.execute(sql, binding)
        self.conn.commit()

    # DELETE ---------------------------------------------------------------------

    def deleteTable(self, table_name):
        ''' delete a table and all associated data
        Param:
            table_name - (str) unique table name
        '''
        table_id = self.getTableID(table_name)

        #remove extractions, contains column references
        self.deleteTableExtractions(table_id)

        binding = (table_id, )
        #remove columns, contains table references
        sql = ''' DELETE FROM OPTIMUS_COLUMN WHERE table_ID = ? '''
        self.c.execute(sql, binding)

        # remove table
        sql = ''' DELETE FROM OPTIMUS_TABLE WHERE table_ID = ? '''
        self.c.execute(sql, binding)

        self.conn.commit()

    def deleteTableExtractions(self, table_id) -> None:
        ''' delete all extractions within a table
        Param: table_id - (int) table that extractions are associated to
        '''
        #get extraction ids in table, allows for individual deletion to be reused
        binding = (table_id, )
        sql = ''' SELECT extraction_ID FROM EXTRACTION WHERE table_id = ? '''
        cursor = self.c.execute(sql, binding)
        extraction_ids = [x[0] for x in cursor.fetchall()]

        # delete each extraction
        for extraction_id in extraction_ids:
            self.deleteTableExtraction(extraction_id)

    def deleteTableExtraction(self, extraction_id):
        ''' delete a single extraction and all associated data (page, boundaries)
        Param:
            extraction_id - (int) of page associated to a given extraction
        '''
        # delete each page in extraction
        page_ids = self.getExtractionPageIDs(extraction_id) #list of page ids
        for page_id in page_ids:
            self.deleteExtractionPage(page_id)

        # delete the extraction
        binding = (extraction_id, )
        sql = ''' DELETE FROM EXTRACTION WHERE extraction_ID = ? '''
        self.c.execute(sql, binding)
        self.conn.commit()
    
    def deleteExtractionPage(self, page_id):
        ''' delete a tables extractions and all associated data
        Param:
            page_id - (int) of page associated to a given extraction
        '''
        #delete page boundaries
        self.deletePageBoundaries(page_id=page_id)

        #delete the page
        binding = (page_id, )
        sql = ''' DELETE FROM EXTRACTION_PAGES WHERE page_ID = ? '''
        self.c.execute(sql, binding)
        self.conn.commit()

    def deletePageBoundaries(self, page_id=None):
        ''' clear all word boundaries associated to a page
        Param:
            page_id - (int) of page associated to a given extraction
        '''
        binding = (page_id, )
        sql = ''' DELETE FROM PAGE_WORD_BOUNDARIES WHERE page_ID = ? '''
        self.c.execute(sql, binding)
        self.conn.commit()

    def clearExtractionPageBlocks(self, page_id):
        ''' delete all page block boundaries associated to a page id
        Param:
            page_id - (int) page id
        '''

        binding = (page_id, )
        sql = ''' DELETE FROM PAGE_BLOCK_BOUNDARIES WHERE page_ID = ? '''
        self.c.execute(sql, binding)

        self.conn.commit()