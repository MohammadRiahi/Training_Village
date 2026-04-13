## get_inventory OK
## read OK
## on OK
## off OK
## set_blinking OK
## set_intensity OK
## indicator OK
## setRFpower OK
## readRFpower OK
## NFCdevice_select OK



import time
import OptogenNFC


NFC_Link = OptogenNFC.NFC_Ctrl()
NFC_Link.com_attempts = 5  ## n times to attemp to stablish communication
NFC_Link.connect()
NFC_Link.get_inventory()
##NFC_Link.NFCdev_UDID = [224,2,89,234,178,67,67,67]
##NFC_Link.NFCdevice_select(1)

##NFC_Link.read('MODE')


##NFC_Link.indicator(0)
NFC_Link.on('CH2')
##NFC_Link.set_intensity('CH1',100)

##NFC_Link.setRFpower(8)

##NFC_Link.readRFpower()

##NFC_Link.set_blinking('CH1',200,40)
##print('\n')
##NFC_Link.off()
##print('\n')
##NFC_Link.on('CH1')
##print('\n')
##

##NFC_Link.indicator(1)

##print(*NFC_Link.NFCdev_UDID)

##NFC_Link.send(msg)
NFC_Link.disconnect()

##print(NFC_Link.modestr2address('CH4'))
##print(NFC_Link.modenum2address(0,4))
##print(NFC_Link.modestr2state('CH1-CH2-OUT'))


##NFC_Link.NFCdevice(1)

##NFC_Link.off()
##NFC_Link.on('CH2')
##print(NFC_Link.UDID)
##print(NFC_Link.read('CH1'))

##NFC_Link.indicator(1)
