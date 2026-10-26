uint16_t readMCP3208(uint8_t csPin, uint8_t channel)
{
    uint16_t output = 0;
    byte commandbits = 0b00000110;
    commandbits |= (channel >> 2);

    SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
    digitalWrite(csPin, LOW);
    
    SPI.transfer(commandbits);
    byte highByte = SPI.transfer((channel & 3) << 6);
    byte lowByte = SPI.transfer(0x00);

    digitalWrite(csPin, HIGH);
    SPI.endTransaction();

    output = ((highByte & 0x0F) << 8) | lowByte;
    return output;
}

void updateFrontSensors()
{
    for (int i = 0; i < SENSOR_COUNT; i++)
    {
        frontSensors[i] = readMCP3208(PIN_CS_FRONT, i);
    }
}

void updateRearSensors()
{
    for (int i = 0; i < SENSOR_COUNT; i++)
    {
        rearSensors[i] = readMCP3208(PIN_CS_REAR, i);
    }
}