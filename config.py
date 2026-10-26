# ---------------- Cameras ----------------

FRONT_CAMERA = "/dev/video0"
REAR_CAMERA = "/dev/video2"

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 15
JPEG_QUALITY = 70


# ---------------- LEDs & Lock ----------------

GREEN_LED_PIN = 16
RED_LED_PIN = 20
LOCK_PIN = 12

UNLOCK_DURATION = 5 # seconds


# ---------------- UART ----------------

UART_DEVICE = "/dev/serial0"
UART_BAUDRATE = 115200


# ---------------- RFID ----------------

RFID_SPI_BUS = 0
RFID_SPI_DEVICE = 0
RFID_RST_PIN = 25

RFID_UID_MASTER = "REPLACE_MASTER_UID"
RFID_UID_ROOM1  = "REPLACE_ROOM1_UID"
RFID_UID_ROOM2  = "REPLACE_ROOM2_UID"
RFID_UID_ROOM3  = "REPLACE_ROOM3_UID"
RFID_UID_HOME   = "REPLACE_HOME_UID"


# ---------------- I2C LCD ----------------

LCD_I2C_ADDRESS = 0x20

LCD_COLUMNS = 20
LCD_ROWS = 4


# ---------------- Server ----------------

SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5000


# ---------------- Sounds ----------------

SOUND_DIRECTORY = "sounds"

WELCOME_SOUND = SOUND_DIRECTORY + "/greetings.mp3"
DELIVERY_COMPLETE_SOUND = SOUND_DIRECTORY + "/delivery_complete.mp3"
HEADING_HOME_SOUND = SOUND_DIRECTORY + "/heading_to_my_home.mp3"
HEADING_DEST_SOUND = SOUND_DIRECTORY + "/heading_to_the_destination.mp3"
INVALID_CARD_SOUND = SOUND_DIRECTORY + "/invalid_card.mp3"
OBSTACLE_SOUND = SOUND_DIRECTORY + "/obstacle_detected.mp3"
ACCESS_GRANTED_SOUND = SOUND_DIRECTORY + "/access_granted.mp3"