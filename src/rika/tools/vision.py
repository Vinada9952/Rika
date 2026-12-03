from PIL import Image
import base64
import cv2
import mss
import os
from rika.config import SCREENSHOT_DIR
from rika.config import USERNAME
from rika.config import WEBCAM_PATH
from rika.errors import NoResponseError
from rika.logs import log
from rika.model import Model


def getCameraIndex( search ):
    return 0 # FIXME

    from pygrabber.dshow_graph import FilterGraph  # Windows uniquement
    devices = FilterGraph().get_input_devices()

    available_cameras = {}

    for device_index, device_name in enumerate( devices ):
        available_cameras[device_index] = device_name

    for index, name in available_cameras.items():
        if name.find( search ) != -1:
            return index

    return -1

# =====================
# IMAGE TO BASE64
# =====================
def image_to_base64( path ):
    path = path.replace( '"', '' )
    with open( path, "rb" ) as f:
        return base64.b64encode( f.read() ).decode()

# =====================
# TOOL: getImage
# =====================
# cap.release()
def getImage( type ):
    if type == "screenshot":
        with mss.mss() as sct:
            # Obtenir la position du curseur
            from ctypes import Structure, POINTER, pointer, CDLL, c_long
            
            class POINT(Structure):
                _fields_ = [("x", c_long), ("y", c_long)]
            
            GetCursorPos = CDLL('user32').GetCursorPos
            pt = POINT()
            GetCursorPos(pointer(pt))
            cursor_x, cursor_y = pt.x, pt.y
            
            # Trouver l'écran contenant le curseur
            cursor_monitor = None
            for i, monitor in enumerate( sct.monitors[1:], start=1 ):
                if (monitor["left"] <= cursor_x <= monitor["left"] + monitor["width"] and
                    monitor["top"] <= cursor_y <= monitor["top"] + monitor["height"]):
                    cursor_monitor = (i, monitor)
                    break
            
            # Si aucun écran n'est trouvé, utiliser le premier écran
            if cursor_monitor is None:
                cursor_monitor = (1, sct.monitors[1])
            
            # Capturer uniquement l'écran du curseur
            i, monitor = cursor_monitor
            shot = sct.grab( monitor )
            img = Image.frombytes( "RGB", shot.size, shot.rgb )
            path = os.path.join( SCREENSHOT_DIR, f"screen_{i}.jpg" )
            img.save( path )

        return f"Screenshot capturé de l'écran {i}"

    if type == "webcam":
        cap = cv2.VideoCapture( getCameraIndex( "USB" ) )
        ret, frame = cap.read()
        if not ret:
            return "Erreur webcam"
        cap.release()
        cv2.imwrite( WEBCAM_PATH, frame )
        return "Image webcam capturée"

    return "Type invalide"

# =====================
# TOOL: analyseImage
# =====================
def analyseImage( type, prompt, renew ):
    messages = []
    if renew:
        getImage( type )

    log( "analyseImage", {"type": type, "prompt": prompt, "renew": renew}, "debug" )

    if type == "screenshot":
        files = sorted( 
            f for f in os.listdir( SCREENSHOT_DIR )
            if f.lower().endswith( ".jpg" )
        )

        if not files:
            if renew:
                return "Aucun screenshot disponible", True
            else:
                return analyseImage( type, prompt, True )
        images = []
        for file in files:
            path = os.path.join( SCREENSHOT_DIR, file )
            image_b64 = image_to_base64( path )
            images.append( image_b64 )

    elif type == "webcam":
        if not os.path.exists( WEBCAM_PATH ):
            return "Aucune image webcam disponible", True

        image_b64 = image_to_base64( WEBCAM_PATH )

    else:
        return "Type invalide", True

    print( "ask model for vision" )
    try:
        # response = Model.askModel( VISION_MODEL, messages, "high", MAX_RETRIES, Model.Verification.rawResponse )
        response = Model.askVisionModel( image_b64, prompt )
    except NoResponseError as e:
        return f"Erreur lors de l'anaylse de l'image", True

    return f"voici le contenu de image. Ne te concentre que sur l'essentiel que {USERNAME} t'a demandé. Fait ce que {USERNAME} te demande de faire avec : " + response, True

