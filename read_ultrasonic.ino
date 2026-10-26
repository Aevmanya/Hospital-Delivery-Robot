int measureDistanceCm(int trigPin, int echoPin)
{
    // Send a 10 microsecond pulse to trigger the ultrasonic sensor
    digitalWrite(trigPin, LOW);
    delayMicroseconds(2);
    digitalWrite(trigPin, HIGH);
    delayMicroseconds(10);
    digitalWrite(trigPin, LOW);

    // Read the echo pin and calculate the distance
    long duration = pulseIn(echoPin, HIGH);
    int distanceCm = (duration * 34) / 2000; // Speed of sound is ~343 m/s, so distance in cm = (duration in microseconds * 0.0343) / 2

    return distanceCm;
}

int getFrontDistanceCm()
{
    frontDistanceCm = measureDistanceCm(PIN_TRIG_FRONT, PIN_ECHO_FRONT);
    return frontDistanceCm;
}

int getRearDistanceCm()
{
    rearDistanceCm = measureDistanceCm(PIN_TRIG_REAR, PIN_ECHO_REAR);
    return rearDistanceCm;
}
