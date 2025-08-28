from gui_director import GuiDirector
from builders.builder_image_view import ImageViewBuilder
from builders.builder_upload_files import UploadFilesViewBuilder
from builders.builder_notebook_view import NotebookViewBuilder


if __name__ == "__main__":

    #builder pattern for GUI creation
    gui = GuiDirector()

    # build Frames within main root window
    gui.buildFrame(UploadFilesViewBuilder(), 'upload_files')
    gui.buildFrame(ImageViewBuilder(), 'image')
    gui.buildFrame(NotebookViewBuilder(), 'notebook')

    gui.loop() #start GUI