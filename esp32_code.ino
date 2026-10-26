
#include <SPI.h>

#define DEBUG 1

// ---- SPI & MCP3208 Pins ----
#define PIN_SPI_MOSI 23
#define PIN_SPI_MISO 19
#define PIN_SPI_SCK 18

#define PIN_CS_FRONT 5
#define PIN_CS_REAR 21

// ---- Motor Pins ----
#define PIN_MOTOR_L_DIR 26
#define PIN_MOTOR_L_PWM 25
#define PIN_MOTOR_R_DIR 33
#define PIN_MOTOR_R_PWM 32

// ---- Ultrasonic Pins ----
#define PIN_TRIG_FRONT 14
#define PIN_ECHO_FRONT 27
#define PIN_TRIG_REAR 4
#define PIN_ECHO_REAR 2

// ---- Sharp IR Sensor Pins ----
#define PIN_SHARP_IR 35

// ---- Battery ADC ----
#define PIN_BATTERY 34

// ---- Constants & Thresholds ----
#define SENSOR_COUNT 8
#define LINE_THRESHOLD 2000        // ADC threshold (12-bit: 0-4095). Below this = black
#define OBSTACLE_THRESHOLD_CM 15
#define TRAY_DETECTION_THRESHOLD_CM 15

// ---- Speed Config ----
#define BASE_SPEED 100
#define MAX_SPEED 150

// ---- Turn / junction-crossing config (TUNE THESE on your actual robot) ----
#define TURN_SPEED 80
#define TURN_DURATION_MS 2000       // how long the pivot spins - adjust until it lines back up on the branch
#define STRAIGHT_CREEP_MS 1500      // blind creep through a junction we're ignoring, so its branch doesn't tug the PID sideways
#define JUNCTION_COOLDOWN_MS 500   // ignore new junction detections for this long after handling one

#define RXD2 16
#define TXD2 17

// Flip these two if a command makes the wheels spin the wrong physical direction
#define DIR_FORWARD HIGH
#define DIR_BACKWARD LOW

uint16_t frontSensors[SENSOR_COUNT] = {0};
uint16_t rearSensors[SENSOR_COUNT] = {0};
int frontDistanceCm = 999;
int rearDistanceCm = 999;

const int sensorWeight[SENSOR_COUNT] = {-3500, -2500, -1500, -500, 500, 1500, 2500, 3500};

enum RobotDestination {
    NONE,
    ROOM_1,
    ROOM_2,
    ROOM_3,
    HOME
};

enum RobotPath {
    NO_PATH,
    HOME_TO_ROOM_1,
    HOME_TO_ROOM_2,
    HOME_TO_ROOM_3,
    ROOM_1_TO_HOME,
    ROOM_1_TO_ROOM_2,
    ROOM_1_TO_ROOM_3,
    ROOM_2_TO_HOME,
    ROOM_2_TO_ROOM_1,
    ROOM_2_TO_ROOM_3,
    ROOM_3_TO_HOME,
    ROOM_3_TO_ROOM_1,
    ROOM_3_TO_ROOM_2
};

enum JunctionState {
    NO_JUNCTION,
    LEFT_JUNCTION,
    RIGHT_JUNCTION,
    T_JUNCTION,
    CROSS_JUNCTION
};

RobotDestination currentDestination = HOME;  // Start at home
RobotDestination goToDestination = HOME;  // No destination initially
RobotPath pathToFollow = NO_PATH;  // No path initially
JunctionState junctionState = NO_JUNCTION;  // No junction initially
uint8_t stops_counter = 0;
unsigned long lastStatusTime = 0;
int runningStatus = 0;
bool manualMode = false;
char currentManualCmd = 'S';
int obstacleStatus = 0;

void setup()
{
    Serial.begin(115200);
    Serial2.begin(115200, SERIAL_8N1, RXD2, TXD2);

    SPI.begin(PIN_SPI_SCK, PIN_SPI_MISO, PIN_SPI_MOSI, -1);

    pinMode(PIN_CS_FRONT, OUTPUT);
    digitalWrite(PIN_CS_FRONT, HIGH);
    pinMode(PIN_CS_REAR, OUTPUT);
    digitalWrite(PIN_CS_REAR, HIGH);

    pinMode(PIN_TRIG_FRONT, OUTPUT);
    pinMode(PIN_ECHO_FRONT, INPUT);
    pinMode(PIN_TRIG_REAR, OUTPUT);
    pinMode(PIN_ECHO_REAR, INPUT);

    pinMode(PIN_MOTOR_L_DIR, OUTPUT);
    pinMode(PIN_MOTOR_L_PWM, OUTPUT);
    pinMode(PIN_MOTOR_R_DIR, OUTPUT);
    pinMode(PIN_MOTOR_R_PWM, OUTPUT);

    Serial.println("Setup complete.");
}

void loop()
{
    determinePath();  // Check for new commands from Raspberry Pi

    if (manualMode)
    {
        executeManualCommand(currentManualCmd);
    }
    else
    {
        if (currentDestination != goToDestination) 
        {
            drive(pathToFollow);  // Follow the determined path
        } 
        else 
        {
            stopMotors();
        }
    }

    if (millis() - lastStatusTime >= 1000)
    {
        lastStatusTime = millis();
        sendStatusToRpi();
    }

    delay(10);  // Loop delay to avoid overwhelming the serial output, reduce to 10ms
}

void sendStatusToRpi() 
{
    int trayStatus = readSharpIR() ? 1 : 0;
    
    if (manualMode) {
        runningStatus = 3; // Manual Control
    } else if (currentDestination != goToDestination) {
        runningStatus = 1; // Moving
    } else if (currentDestination == goToDestination && runningStatus == 1) {
        runningStatus = 2; // Arrived at a room waiting for card
    } else {
        runningStatus = 0; // Idle at home
    }

    // Read Battery (assuming voltage divider mapped to 0-4095 range)
    int rawBat = analogRead(PIN_BATTERY);
    // Rough estimation: 0-4095 -> 0-100%
    int batteryPct = map(rawBat, 1500, 2800, 0, 100);
    batteryPct = constrain(batteryPct, 0, 100);
    batteryPct = 90;

    // Format: <TRAY_STATUS>,<DESTINATION>,<RUNNING_STATUS>,<OBSTACLE_STATUS>,<BATTERY>
    Serial.print(trayStatus);
    Serial.print(",");
    Serial.print(currentDestination);
    Serial.print(",");
    Serial.print(runningStatus);
    Serial.print(",");
    Serial.print(obstacleStatus);
    Serial.print(",");
    Serial.println(batteryPct);
}