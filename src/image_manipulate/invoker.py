from collections import OrderedDict

class Invoker(object):
    ######################################################
    # tracks execution of command pattern
    # each command is class calling its implemented execute method
    ######################################################

    def __init__(self) -> None:
        #key: command class, value is tuple (command object, execute arguments *args)
        self._history = OrderedDict() 

    @property
    def history(self):
        return self._history

    def clearHistory(self) -> None:
        self._history.clear()

    def executeCommands(self) -> None:
        for _, (command, *args) in self._history.items():
            command.execute(*args)

    def orderCommand(self, *args, command=None) -> None:
        if not command: #command required
            return

        self.removeCommand(command) #attempt remove
        #command stored in order
        self._history[type(command).__name__] = (command, *args) 

    def removeCommand(self, command):
        try:
            self._history.move_to_end(type(command).__name__, last=True)
            self._history.popitem(last=True)
        except KeyError: #no command stored to remove
            pass