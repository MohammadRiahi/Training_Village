

import OptogenNFC

## Initialize
NFC_Link = OptogenNFC.NFC_Ctrl()

## Set 2 redundant attempts to stablish communication
NFC_Link.com_attempts = 2

## Connect to the PDC box
NFC_Link.connect()

## Get the inventory
NFC_Link.get_inventory()

## If only one device in the inventory, there is no need
## to select any device.
## The blinking frequency is given in oscillation period (ms)
## will be updated after you turn off and turn back on your device.
## Updating the intensity level follows the same workflow.
## Example for working on CH1, but same applys for CH2.

## Set F = 20 Hz (T = 50 ms), and 40 % duty cycle on CH1
NFC_Link.off()
## Have a ~50 ms pause here
NFC_Link.set_blinking('CH1',50,40)
## Have a ~50 ms pause here
NFC_Link.on('CH1')

## Set intenisty level of 95 % on CH1
NFC_Link.off()
## Have a ~50 ms pause here
NFC_Link.set_intensity('CH1',95)
## Have a ~50 ms pause here
NFC_Link.on('CH1')

## Read the RF power on the PDC box
NFC_Link.readRFpower()

## Set 6 W RF power in the PDC box
## Values from 2 to 12 are allowed only
NFC_Link.setRFpower(6)

## Disconnect from the PDC box. 
NFC_Link.disconnect()



