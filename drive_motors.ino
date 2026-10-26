void stopMotors()
{
    analogWrite(PIN_MOTOR_L_PWM, 0);
    analogWrite(PIN_MOTOR_R_PWM, 0);
}

void driveMotors(uint8_t leftSpeed, uint8_t rightSpeed, bool leftDirection, bool rightDirection)
{
    if (getFrontDistanceCm() < OBSTACLE_THRESHOLD_CM || getRearDistanceCm() < OBSTACLE_THRESHOLD_CM) {
        obstacleStatus = 1;
        stopMotors();
        return;
    }

    obstacleStatus = 0;

    // Set direction pins
    digitalWrite(PIN_MOTOR_L_DIR, leftDirection);
    digitalWrite(PIN_MOTOR_R_DIR, rightDirection);

    // Set PWM values
    analogWrite(PIN_MOTOR_L_PWM, leftSpeed);
    analogWrite(PIN_MOTOR_R_PWM, rightSpeed);
}

void drive(RobotPath path)
{
    switch (path)
    {
        case HOME_TO_ROOM_1:
            followLine(DIR_FORWARD);
            if (junctionState == RIGHT_JUNCTION && stops_counter == 0) 
            {
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnRightForward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 1) 
            {
                stopMotors();
                currentDestination = ROOM_1;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 1");
            }
            break;

        case HOME_TO_ROOM_2:
            followLine(DIR_FORWARD);
            if (junctionState == RIGHT_JUNCTION && stops_counter == 0) 
            {
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goForward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1) 
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnLeftForward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = ROOM_2;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 2");
            }
            break;

        case HOME_TO_ROOM_3:
            followLine(DIR_FORWARD);
            if (junctionState == RIGHT_JUNCTION && stops_counter == 0) 
            {
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goForward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1) 
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goForward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = ROOM_3;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 3");
            }
            break;

        case ROOM_1_TO_HOME:
            followLine(DIR_BACKWARD);
            if (junctionState == T_JUNCTION && stops_counter == 0) 
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnLeftBackward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 1) 
            {
                stopMotors();
                currentDestination = HOME;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Home");
            }
            break;

        case ROOM_1_TO_ROOM_2:
            if (stops_counter == 0)
            {
                followLine(DIR_BACKWARD);
            }
            else if (stops_counter >= 1)
            {
                followLine(DIR_FORWARD);
            }

            if (junctionState == T_JUNCTION && stops_counter == 0) 
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnLeftBackward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1) 
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnLeftForward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = ROOM_2;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 2");
            }
            break;

        case ROOM_1_TO_ROOM_3:
            if (stops_counter == 0)
            {
                followLine(DIR_BACKWARD);
            }
            else if (stops_counter >= 1)
            {
                followLine(DIR_FORWARD);
            }

            if (junctionState == T_JUNCTION && stops_counter == 0) 
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnLeftBackward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1) 
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goForward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = ROOM_3;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 3");
            }
            break;

        case ROOM_2_TO_HOME:
            followLine(DIR_BACKWARD);
            if (junctionState == T_JUNCTION && stops_counter == 0) 
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnRightBackward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1) 
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goBackward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = HOME;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Home");
            }
            break;

        case ROOM_2_TO_ROOM_1:
            if (stops_counter <= 1)
            {
                followLine(DIR_BACKWARD);
            }
            else if (stops_counter >= 2)
            {
                followLine(DIR_FORWARD);
            }
            if (junctionState == T_JUNCTION && stops_counter == 0) 
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnRightBackward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1)
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnRightBackward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = ROOM_1;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 1");
            }
            break;

        case ROOM_2_TO_ROOM_3:
            if (stops_counter == 0)
            {
                followLine(DIR_BACKWARD);
            }
            else if (stops_counter >= 1)
            {
                followLine(DIR_FORWARD);
            }
            if (junctionState == T_JUNCTION && stops_counter == 0) 
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnRightBackward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 1) 
            {
                stopMotors();
                currentDestination = ROOM_3;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 3");
            }
            break;
        
        case ROOM_3_TO_HOME:
            followLine(DIR_BACKWARD);
            if (junctionState == RIGHT_JUNCTION && stops_counter == 0) 
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goBackward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1) 
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goBackward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = HOME;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Home");
            }
            break;

        case ROOM_3_TO_ROOM_1:
            if (stops_counter <= 1)
            {
                followLine(DIR_BACKWARD);
            }
            else if (stops_counter >= 2)
            {
                followLine(DIR_FORWARD);
            }
            if (junctionState == RIGHT_JUNCTION && stops_counter == 0)
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                goBackward();
            }
            else if (junctionState == LEFT_JUNCTION && stops_counter == 1) 
            {
                stops_counter = 2;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnRightBackward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 2) 
            {
                stopMotors();
                currentDestination = ROOM_1;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 1");
            }
            break;

        case ROOM_3_TO_ROOM_2:
            if (stops_counter == 0)
            {
                followLine(DIR_BACKWARD);
            }
            else if (stops_counter >= 1)
            {
                followLine(DIR_FORWARD);
            }
            if (junctionState == RIGHT_JUNCTION && stops_counter == 0)
            {   
                stops_counter = 1;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                turnLeftBackward();
            }
            else if (junctionState == T_JUNCTION && stops_counter == 1) 
            {
                stopMotors();
                currentDestination = ROOM_2;
                stops_counter = 0;
                junctionState = NO_JUNCTION;  // Reset junction state after handling
                Serial.println("Arrived at Room 2");
            }
            break;
            
        default:
            stopMotors();
            Serial.println("Unknown path. Stopping motors.");
            break;
    }
}

void followLine(bool direction)
{
    int weightedSum = 0;
    int totalWeight = 0;
    int leftBlackCount = 0;
    int rightBlackCount = 0;

    if (direction == DIR_FORWARD)
    {
        updateFrontSensors();

        for (int i = 0; i < SENSOR_COUNT; i++)
        {
            weightedSum += frontSensors[i] * sensorWeight[i];
            totalWeight += frontSensors[i];

            if (frontSensors[i] < LINE_THRESHOLD)
            {
                if (i < SENSOR_COUNT / 2) 
                {
                    leftBlackCount++;
                }
                else
                {
                    rightBlackCount++;
                }
            }
        }

        if (leftBlackCount >= 3 && rightBlackCount <= 2)
        {
            junctionState = RIGHT_JUNCTION;
            Serial.println("Right junction");
            stopMotors();
            return;
        }
        else if (rightBlackCount >= 3 && leftBlackCount <= 2)
        {
            junctionState = LEFT_JUNCTION;
            Serial.println("Left junction");
            stopMotors();
            return;
        }
        else if (leftBlackCount >= 3 && rightBlackCount >= 3)
        {
            junctionState = T_JUNCTION;
            Serial.println("Center/cross junction");
            stopMotors();
            return;
        }

        if (totalWeight > 0)
        {
            int error = weightedSum / totalWeight;
            int leftSpeed = constrain(150 + error / 10, 0, MAX_SPEED);
            int rightSpeed = constrain(150 - error / 10, 0, MAX_SPEED);

            if (error > 30)
            {
                leftSpeed = MAX_SPEED;
                rightSpeed = 0;
            }
            else if (error < -30)
            {
                leftSpeed = 0;
                rightSpeed = MAX_SPEED;
            }

            driveMotors(leftSpeed, rightSpeed, DIR_FORWARD, DIR_FORWARD);
        }
        else
        {
            // If no line is detected, stop the motors
            stopMotors();
        }
    }
    else
    {
        updateRearSensors();

        for (int i = 0; i < SENSOR_COUNT; i++)
        {
            weightedSum += rearSensors[i] * sensorWeight[i];
            totalWeight += rearSensors[i];

            if (rearSensors[i] < LINE_THRESHOLD)
            {
                if (i < SENSOR_COUNT / 2) 
                {
                    leftBlackCount++;
                }
                else
                {
                    rightBlackCount++;
                }
            }
        }

        if (leftBlackCount >= 3 && rightBlackCount <= 2)
        {
            junctionState = RIGHT_JUNCTION;
            Serial.println("Right junction");
            stopMotors();
            return;
        }
        else if (rightBlackCount >= 3 && leftBlackCount <= 2)
        {
            junctionState = LEFT_JUNCTION;
            Serial.println("Left junction");
            stopMotors();
            return;
        }
        else if (leftBlackCount >= 3 && rightBlackCount >= 3)
        {
            junctionState = T_JUNCTION;
            Serial.println("Center/cross junction");
            stopMotors();
            return;
        }

        if (totalWeight > 0)
        {
            int error = weightedSum / totalWeight;
            int leftSpeed = constrain(150 - error / 10, 0, MAX_SPEED);
            int rightSpeed = constrain(150 + error / 10, 0, MAX_SPEED);

            if (error < -30)
            {
                leftSpeed = MAX_SPEED;
                rightSpeed = 0;
            }
            else if (error > 30)
            {
                leftSpeed = 0;
                rightSpeed = MAX_SPEED;
            }

            driveMotors(leftSpeed, rightSpeed, DIR_BACKWARD, DIR_BACKWARD);
        }
        else
        {
            // If no line is detected, stop the motors
            stopMotors();
        }

    }
}

void turnLeftForward()
{
    stopMotors();
    delay(STRAIGHT_CREEP_MS);
    driveMotors(BASE_SPEED, BASE_SPEED, DIR_FORWARD, DIR_FORWARD);
    delay(STRAIGHT_CREEP_MS);
    driveMotors(MAX_SPEED, MAX_SPEED, DIR_BACKWARD, DIR_FORWARD);
    delay(TURN_DURATION_MS);
    // driveMotors(BASE_SPEED, BASE_SPEED, DIR_FORWARD, DIR_FORWARD);
    // delay(STRAIGHT_CREEP_MS);
    stopMotors();
    delay(JUNCTION_COOLDOWN_MS);
}

void turnRightForward()
{
    stopMotors();
    delay(STRAIGHT_CREEP_MS);
    driveMotors(BASE_SPEED, BASE_SPEED, DIR_FORWARD, DIR_FORWARD);
    delay(STRAIGHT_CREEP_MS);
    driveMotors(MAX_SPEED, MAX_SPEED, DIR_FORWARD, DIR_BACKWARD);
    delay(TURN_DURATION_MS);
    // driveMotors(BASE_SPEED, BASE_SPEED, DIR_FORWARD, DIR_FORWARD);
    // delay(STRAIGHT_CREEP_MS);
    stopMotors();
    delay(JUNCTION_COOLDOWN_MS);
}

void turnLeftBackward()
{
    stopMotors();
    delay(STRAIGHT_CREEP_MS);
    driveMotors(BASE_SPEED, BASE_SPEED, DIR_BACKWARD, DIR_BACKWARD);
    delay(STRAIGHT_CREEP_MS);
    driveMotors(MAX_SPEED, MAX_SPEED, DIR_BACKWARD, DIR_FORWARD);
    delay(TURN_DURATION_MS);
    // driveMotors(BASE_SPEED, BASE_SPEED, DIR_BACKWARD, DIR_BACKWARD);
    // delay(STRAIGHT_CREEP_MS);
    stopMotors();
    delay(JUNCTION_COOLDOWN_MS);
}

void turnRightBackward()
{
    stopMotors();
    delay(STRAIGHT_CREEP_MS);
    driveMotors(BASE_SPEED, BASE_SPEED, DIR_BACKWARD, DIR_BACKWARD);
    delay(STRAIGHT_CREEP_MS);
    driveMotors(MAX_SPEED, MAX_SPEED, DIR_FORWARD, DIR_BACKWARD);
    delay(TURN_DURATION_MS);
    // driveMotors(BASE_SPEED, BASE_SPEED, DIR_BACKWARD, DIR_BACKWARD);
    // delay(STRAIGHT_CREEP_MS);
    stopMotors();
    delay(JUNCTION_COOLDOWN_MS);
}

void goForward()
{
    stopMotors();
    delay(STRAIGHT_CREEP_MS);
    driveMotors(BASE_SPEED, BASE_SPEED, DIR_FORWARD, DIR_FORWARD);
    delay(STRAIGHT_CREEP_MS);
}

void goBackward()
{
    stopMotors();
    delay(STRAIGHT_CREEP_MS);
    driveMotors(BASE_SPEED, BASE_SPEED, DIR_BACKWARD, DIR_BACKWARD);
    delay(STRAIGHT_CREEP_MS);
}

void executeManualCommand(char cmd)
{
    switch(cmd)
    {
        case 'F': 
            driveMotors(BASE_SPEED, BASE_SPEED, DIR_FORWARD, DIR_FORWARD); 
            break;
        case 'K': 
            driveMotors(BASE_SPEED, BASE_SPEED, DIR_BACKWARD, DIR_BACKWARD); 
            break;
        case 'L': 
            driveMotors(TURN_SPEED, TURN_SPEED, DIR_BACKWARD, DIR_FORWARD); 
            break;
        case 'R': 
            driveMotors(TURN_SPEED, TURN_SPEED, DIR_FORWARD, DIR_BACKWARD); 
            break;
        case 'I': 
            driveMotors(TURN_SPEED/2, BASE_SPEED, DIR_FORWARD, DIR_FORWARD); 
            break;
        case 'O': 
            driveMotors(BASE_SPEED, TURN_SPEED/2, DIR_FORWARD, DIR_FORWARD); 
            break;
        case 'J': 
            driveMotors(TURN_SPEED/2, BASE_SPEED, DIR_BACKWARD, DIR_BACKWARD); 
            break;
        case 'N': 
            driveMotors(BASE_SPEED, TURN_SPEED/2, DIR_BACKWARD, DIR_BACKWARD); 
            break;
        case 'S':
        default:  
            stopMotors(); 
            break;
    }
}
