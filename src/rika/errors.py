from rika.logs import log


class ExitAgent( Exception ):
    def __init__(self, message = "Agent exit"):
        log( "ExitAgent", message, "error" )

class NotValidResponse( Exception ):
    def __init__(self, message):
        log( "NotValidResponse", message, "error" )

class NoResponseError( Exception ):
    def __init__(self, message):
        log( "NoResponseError", message, "error" )

class FunctionEnd( SystemExit ):
    pass

