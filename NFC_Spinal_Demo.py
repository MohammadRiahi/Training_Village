

import OptogenNFC
import time

## Initialize
NFC_Link = OptogenNFC.NFC_Ctrl()

## Set 2 redundant attempts to stablish communication
NFC_Link.com_attempts = 2

## Connect to the PDC box
NFC_Link.connect()

## Get the inventory
NFC_Link.get_inventory()
time.sleep(5)

NFC_Link.set_blinking('CH1',100,50)

NFC_Link.set_intensity('CH1',100)
time.sleep(1)

NFC_Link.set_intensity('CH1',95)
time.sleep(1)

NFC_Link.set_intensity('CH1',90)
time.sleep(1)

NFC_Link.set_intensity('CH1',85)
time.sleep(1)

NFC_Link.set_intensity('CH1',80)


NFC_Link.disconnect()



