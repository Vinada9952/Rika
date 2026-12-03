import warnings

from plyer import notification
from rika.config import ASSISTANT_NAME
from rika.config import NOTIFICATIONS

# plyer prévient (une fois par notification) que le module dbus manque, puis se rabat sur notify-send
warnings.filterwarnings( "ignore", message="The Python dbus package is not installed", category=UserWarning )


def sendNotification( message ):
    if NOTIFICATIONS:
        try:
            notification.notify(
                title=ASSISTANT_NAME,
                message=message,
                app_name=ASSISTANT_NAME,
                timeout=3
            )
        except Exception as e:  # plyer lève NotImplementedError / erreurs D-Bus selon l'OS
            # une notification ratée ne doit jamais interrompre l'assistant
            print( f"Notification impossible : {e}" )
