bool readSharpIR()
{
    int rawADC = analogRead(PIN_SHARP_IR);
    
    // Protect against zero
    if (rawADC < 10) {
        return 80;  // Max distance
    }
    
    float volts = rawADC * 0.0008056640625; // (3.3/4096)
    int distance_cm = 29.988 * pow(volts, -1.173);

    if (distance_cm < TRAY_DETECTION_THRESHOLD_CM) {
        return true;  // Object in tray detected
    }
    return false;  // No object in tray
}