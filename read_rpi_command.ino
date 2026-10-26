void readCommand() 
{
  if (!Serial.available())
  {
    return;
  }

  char cmd = Serial.read();
  if (cmd == '1') 
  {
    goToDestination = ROOM_1;
  } 
  else if (cmd == '2') 
  {
    goToDestination = ROOM_2;
  }
  else if (cmd == '3') 
  {
    goToDestination = ROOM_3;
  } 
  else if (cmd == 'H' || cmd == 'h') 
  {
    goToDestination = HOME;
  } 
  else if (cmd == 'M' || cmd == 'm') 
  {
    manualMode = true;
    currentManualCmd = 'S';
  }
  else if (cmd == 'A' || cmd == 'a') 
  {
    manualMode = false;
    currentManualCmd = 'S';
  }
  else if (manualMode)
  {
    // Directional commands only apply in manual mode
    if (cmd == 'F' || cmd == 'K' || cmd == 'L' || cmd == 'R' || 
        cmd == 'I' || cmd == 'O' || cmd == 'J' || cmd == 'N' || cmd == 'S')
    {
      currentManualCmd = cmd;
    }
  }
}

void determinePath() 
{
    readCommand();  // Read the latest command from the Raspberry Pi

    if (goToDestination == NONE || currentDestination == goToDestination) 
    {
        stops_counter = 0;  // Reset stops counter if no destination or already at destination
        return;
    }

    if (currentDestination != goToDestination) 
    {
        switch (goToDestination) 
        {
            case ROOM_1:
                if (currentDestination == HOME)
                {
                    Serial.println("Heading to Room 1");
                    pathToFollow = HOME_TO_ROOM_1;
                } 
                else if (currentDestination == ROOM_2) 
                {
                    Serial.println("Heading to Room 1 from Room 2");
                    pathToFollow = ROOM_2_TO_ROOM_1;
                } 
                else if (currentDestination == ROOM_3) 
                {
                    Serial.println("Heading to Room 1 from Room 3");
                    pathToFollow = ROOM_3_TO_ROOM_1;
                }
                break;
            case ROOM_2:
                if (currentDestination == HOME)
                {
                    Serial.println("Heading to Room 2");
                    pathToFollow = HOME_TO_ROOM_2;
                } 
                else if (currentDestination == ROOM_1) 
                {
                    Serial.println("Heading to Room 2 from Room 1");
                    pathToFollow = ROOM_1_TO_ROOM_2;
                } 
                else if (currentDestination == ROOM_3) 
                {
                    Serial.println("Heading to Room 2 from Room 3");
                    pathToFollow = ROOM_3_TO_ROOM_2;
                }
                break;
            case ROOM_3:
                if (currentDestination == HOME)
                {
                    Serial.println("Heading to Room 3");
                    pathToFollow = HOME_TO_ROOM_3;
                } 
                else if (currentDestination == ROOM_1) 
                {
                    Serial.println("Heading to Room 3 from Room 1");
                    pathToFollow = ROOM_1_TO_ROOM_3;
                } 
                else if (currentDestination == ROOM_2) 
                {
                    Serial.println("Heading to Room 3 from Room 2");
                    pathToFollow = ROOM_2_TO_ROOM_3;
                }
                break;
            case HOME:
                if (currentDestination == ROOM_1)
                {
                    Serial.println("Heading back to Home from Room 1");
                    pathToFollow = ROOM_1_TO_HOME;
                } 
                else if (currentDestination == ROOM_2) 
                {
                    Serial.println("Heading back to Home from Room 2");
                    pathToFollow = ROOM_2_TO_HOME;
                } 
                else if (currentDestination == ROOM_3) 
                {
                    Serial.println("Heading back to Home from Room 3");
                    pathToFollow = ROOM_3_TO_HOME;
                }
                break;
            default:
                Serial.println("No destination set.");
                break;
        }
    }
}