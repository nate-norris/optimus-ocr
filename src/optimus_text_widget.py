import tkinter as tk

class OptimusTextWidget(tk.Text):
    '''
    view all the block-word text
    highlight colors over words depending on if they are select, priority, extracte, etc
    delete specific characters based off what is selected
    replace specific characters based off what is selected
    allow word closest word to be selected and counted as last selected


    '''

    def __init__(self, frame):
        ''' initialize Text widget
        Param: frame - the frame the tk.Text widget will fill
        '''
        self.widget = super().__init__(frame, state=tk.NORMAL, bg='white')
        print(self.widget)
        # self.widget.pack()

    def display(self):
        pass
        #display text given from block objects
        #bind tags to words for highlighting purpose

    def reset(self):
        pass
        #clear all text

    def delete(self):
        pass
        #delete specific chars

    def replace(self):
        pass
        #replace specific chars with one or more chars


'''
To disable editing, set the state option to DISABLED
must configure text from DISABLED to NORMAL whenver modifying text
text.configure(state='normal')
text.insert('end', 'Some Text')
text.configure(state='disabled')


overstrike (flag)
If non-zero, the text widget draws a line over the text that has this tag. For best results, you should use overstrike fonts instead.

spacing1 (distance)
Spacing to use above the first line in a block of text having this tag. Default is 0 (no extra spacing).
spacing2 (distance)
Spacing to use between the lines in a block of text having this tag. Default is 0 (no extra spacing).
spacing3 (distance)
Spacing to use after the last line of text in a block of text having this tag. Default is 0 (no extra spacing).

text.tag_config("n", background="yellow", foreground="red")
    text.tag_config("a", foreground="blue")
    text.insert(contents, ("n", "a"))
    text.insert(END, "hello, ")
    text.insert(END, "world")
text.insert(END, "link", ("a", "href"+href))

text.delete(1.0, END)
 text.delete(INSERT)
    text.delete(button)

    background, borderwidth, cursor,
 |          exportselection, font, foreground,
 |          highlightbackground, highlightcolor,
 |          highlightthickness, insertbackground,
 |          insertborderwidth, insertofftime,
 |          insertontime, insertwidth, padx, pady,
 |          relief, selectbackground,
 |          selectborderwidth, selectforeground,
 |          setgrid, takefocus,
 |          xscrollcommand, yscrollcommand,

 WIDGET-SPECIFIC OPTIONS
 |
 |          autoseparators, height, maxundo,
 |          spacing1, spacing2, spacing3,
 |          state, tabs, undo, width, wrap,

  |  delete(self, index1, index2=None)
 |      Delete the characters between INDEX1 and INDEX2 (not included).

  |  get(self, index1, index2=None)
 |      Return the text from INDEX1 to INDEX2 (not included).

  |  insert(self, index, chars, *args)
 |      Insert CHARS before the characters at INDEX. An additional
 |      tag can be given in ARGS. Additional CHARS and tags can follow in ARGS.

  |  replace(self, index1, index2, chars, *args)
 |      Replaces the range of characters between index1 and index2 with
 |      the given characters and tags specified by args.
 |
 |      See the method insert for some more information about args, and the
 |      method delete for information about the indices.

  |  tag_add(self, tagName, index1, *args)
 |      Add tag TAGNAME to all characters between INDEX1 and index2 in ARGS.
 |      Additional pairs of indices may follow in ARGS.

use for individual word selection inside of text widget possibly?
  |  tag_bind(self, tagName, sequence, func, add=None)
 |      Bind to all characters with TAGNAME at event SEQUENCE a call to function FUNC.
 |
 |      An additional boolean parameter ADD specifies whether FUNC will be
 |      called additionally to the other bound function or whether it will
 |      replace the previous function. See bind for the return value.


  |  tag_cget(self, tagName, option)
 |      Return the value of OPTION for tag TAGNAME.
 |
 |  tag_config = tag_configure(self, tagName, cnf=None, **kw)
 |
 |  tag_configure(self, tagName, cnf=None, **kw)
 |      Configure a tag TAGNAME.
 |
 |  tag_delete(self, *tagNames)
 |      Delete all tags in TAGNAMES.

 |  tag_lower(self, tagName, belowThis=None)
 |      Change the priority of tag TAGNAME such that it is lower
 |      than the priority of BELOWTHIS.

 |  tag_names(self, index=None)
 |      Return a list of all tag names.

possibly apply to word, block, priority etc
 |  tag_nextrange(self, tagName, index1, index2=None)
 |      Return a list of start and end index for the first sequence of
 |      characters between INDEX1 and INDEX2 which all have tag TAGNAME.
 |      The text is searched forward from INDEX1.

 |  destroy(self)
 |      Destroy this and all descendants widgets.





'''