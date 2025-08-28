
import os
from datetime import datetime

# import PyInstaller.building.datastruct.Tree
# #list of tuples of length 3 containing (srcfile?, destination?, type)
# import PyInstaller.building.datastruct.Toc 
import PyInstaller.__main__

class Utils(object):

    @staticmethod
    def getCurrentDate():
        ''' get current time Year-Month-Day formatted
        Returns - string of current date
        '''
        return datetime.now().strftime("%m-%d-%Y")

    @staticmethod
    def getCurrentTime():
        ''' get current time Year-Month-Day_Hour_Minute_Second formatted
        Returns - string of current time
        '''
        return datetime.now().strftime("%H:%M:%S")

    @staticmethod
    def convertColonPrintable(colonString):
        ''' standard ':' colons are not printable in directories and must be subsituted with an ascii replaceable char
        Param - colonString - string containing possible colons
        Returns - string with printable colon replaced
        '''
        colon = u'\uA789'
        return colonString.replace(':', colon)


class OptimusExecutable(object):

    def createExecutable(self):
        args = self._getArgs()
        configs = self._getConfiguration()

        PyInstaller.__main__.run(pyi_args=args, pyi_config=configs)

    def _getArgs(self):
        ''' pyi_args for PyInstaller
            KNOWN OPTIONS ...
            --runtime-tmpdir: for onefile builds places temporary files during program execution
                in a directory other than OS specified
            --onedir
            --onefile
            --icon DIR
                when including path do not use relative imports. the base directory will be
                modified to include dist directory path.  if icon fails recreate and try again
                at 48x48 https://icoconvert.com/
            --add-data <SRC;DEST or SRC:DEST>
                Additional non-binary files or folders to be added to the executable. 
                The path separator is platform specific, os.pathsep (which is ; on Windows and : on most
                unix systems) is used. This option can be used multiple times.

            -r RESOURCE, --resource RESOURCE
                Add or update a resource to a Windows executable. The RESOURCE is one to four items, 
                FILE[,TYPE[,NAME[,LANGUAGE]]]. FILE can be a data file or an exe/dll. For data files, 
                at least TYPE and NAME must be specified. LANGUAGE defaults to 0 or may be specified 
                as wildcard * to update all resources of the given TYPE and NAME.
                For exe/dll files, all resources from FILE will be added/updated to the final executable 
                if TYPE, NAME and LANGUAGE are omitted or specified as wildcard *.This option can be 
                used multiple times.

            [-h] 
            [-v] 
            [-D] 
            [-F] 
            [--specpath DIR] 
            [-n NAME] 
            [--add-data <SRC;DEST(windows) or SRC:DEST(unix)>]
            [--add-binary <SRC;DEST or SRC:DEST>] 
            [-p DIR] 
            [--hidden-import MODULENAME]
            [--additional-hooks-dir HOOKSPATH] 
            [--runtime-hook RUNTIME_HOOKS] 
            [--exclude-module EXCLUDES]
            [--key KEY] 
            [-d or --debug {all,imports,bootloader,noarchive}] 
            [-s] 
            [--noupx] 
            [--upx-exclude FILE] 
            [-c, --console, --nowindowed]
            [-w, --windowed, --noconsole] 
            [-i <FILE.ico or FILE.exe,ID or FILE.icns>] 
            [--version-file FILE] 
            [-m <FILE or XML>]
            [-r RESOURCE] 
            [--uac-admin] 
            [--uac-uiaccess] 
            [--win-private-assemblies]
            [--win-no-prefer-redirects] 
            [--osx-bundle-identifier BUNDLE_IDENTIFIER]
            [--runtime-tmpdir PATH] 
            [--bootloader-ignore-signals] 
            [--distpath DIR] 
            [--workpath WORKPATH]
            [-y] 
            [--upx-dir UPX_DIR] 
            [-a] 
            [--clean] 
            [--log-level LEVEL]
            scriptname [scriptname ...]
        '''
        package_name = 'Optimus' #application name
        scriptname = '__main__.py' # source of project execution __name__ == '__main__'
        # icon_dir = os.getcwd()+'\\packaged\\icon.ico'     #
        # png_dir = os.getcwd()+'\\packaged\\icon.png'

        date_time = Utils.getCurrentDate()+' '+\
            Utils.convertColonPrintable(Utils.getCurrentTime()) 
        a = [
            '--name=%s' % package_name,
            '--distpath='+'.\\packaged\\'+date_time+'\\dist', # bundled app
            '--workpath='+'.\\packaged\\'+date_time+'\\build', # temporary work files, .log, .pyz and etc.
            '--specpath='+'.\\packaged\\'+date_time+'\\',  # .spec file created stored
            #'--icon=%s' % icon_dir, # Tally icon for executable
            #'--onefile',
            '--console',
            '--debug=all',  #{all,imports,bootloader,noarchive}] 
            '--onedir',
            #'--add-data=%s' % png_dir+';.',
            #'--windowed', #show current status in console
            '--clean', # overwrites pyinstaller changes
            scriptname,
        ]
        return a

    def _getConfiguration(self):
        ''' 
        Configurations.... from PyInstaller.config import CONF
        current known configuration variables..
            cachedir, hasUPX, hiddenimports, noconfirm, 
            pathex (defined as empty already in config), ui_admin, ui_access,
            upx_dir, workpath
        '''
        c = dict()
        # c['pathex'] = [] #default PyInstaller config

        if len(c) > 0:
            return c
        else:
            return None


if __name__ == '__main__':
    OptimusExecutable().createExecutable()