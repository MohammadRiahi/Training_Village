## This is an open source script, it is under testing and is part of
## a near future publication. Refrain from distributing until cleared
## version has been released.

## Abraham Vazquez-Guardado
## Evanston IL, Fall 2019
## Rogers Lab

## First distribution Dec 3rd 2019

# Optogenetics Library for controlling the FEIG NFC Reader
import usb
import subprocess
import sys
import time
import glob
import re
import subprocess
import resources
import math

class NFC_Ctrl:

    usb_devices = []
    active_flag = False
    recieving_flag = False
    current_connection = None
    
    com_attempts = 5
    
    NFCdev_UDIDs = []
    NFCdev_UDID = []
    NFCdev_indicator = 0
    NFCdev_channel = 0
    NFCdev_mode = 0
    NFCdev_T1 = 0
    NFCdev_DC1 = 0
    NFCdev_T2 = 0
    NFCdev_DC2 = 0
    NFCdev_acknowledge = 0

    RFpower = 2
    output = None
    
    def __init__(self):
        dev = usb.core.find(find_all=True)
        for cfn in dev:
            if cfn.idVendor == 2737:
                print('NeuroLux PDC box found.')
                self.usb_device = [cfn.idVendor,cfn.idProduct]
                return
        print('No USB hardware for the NeuroLux PDC box found.')

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Connects to the RF module previously found via USB
    def connect(self):
        if self.active_flag:
            self.current_connection.close()
        try:
            [vid, pid] = self.usb_device
            self.current_connection = usb.core.find(idVendor=vid, idProduct=pid)
            self.current_connection.reset()
            if self.current_connection is None:
                raise ValueError('Our device is not connected')
            for cfg in self.current_connection:
                for i in range(cfg.bNumInterfaces):
                    if self.current_connection.is_kernel_driver_active(i):
                        self.current_connection.detach_kernel_drive(i)
            
            print('NeuroLux PDC box connected.')
            self.current_connection.set_configuration()
            self.current_connection.baudrate = 115200
            self.current_connection.default_timeout = 5
            self.active_flag = True
            return True
        except:
            return False
        
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
    def disconnect(self):
        self.active_flag = False
        if self.current_connection is not None:
            usb.util.dispose_resources(self.current_connection)
        self.current_connection = None
        print('NeuroLux PDC box disconnected.')

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
    def readRFpower(self):
        ## Check if connection is active!
        msg = [2,0,13,255,138,2,1,1,0,3,1]
        data = self.send(msg)
        if data == 0:
            print('No response, probably PDC box is not connected.')
            return
        print('RF power = ' + str(data[12]) + ' W')
        self.RFpower = data[13];

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def setRFpower(self,power):
        msg = [2,0,44,255,139,2,1,1,1,30,0,3,0,8,power,128,0,0,0,0,0,0,0,0,0,128,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
        ##msg = [2,0,44,255,139,2,1,1,1,30,0,3,0,8,power,128,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
        data = self.send(msg)
        if data == 0:
            print('No response, probably PDC box is not connected.')
            return
               
        self.RFpower = power
        if data[5] == 0:
            msg = [2,0,7,255,99]
            data = self.send(msg)

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def send(self, msg):
        msg = self.CRC16(msg)
        msg0 = ''
        if msg == []:
            return None
        msg0 = '|>>>: '
        for i in msg:
            strtmp = str(hex(i))[2:]
            if len(strtmp) == 1:
                msg0 += '0' + str(hex(i))[2:] + ' '
            if len(strtmp) == 2:
                msg0 += str(hex(i))[2:] + ' '
                
        data = None
        print(msg0)
        msgx = msg
        if self.active_flag:
            count = 0
            while 1:
##            data = self.current_connection.read(129, 128)
                self.current_connection.write(2,msgx)
                self.recieving_flag = True
                time.sleep(0.25)     # Update with time hold on
                data = self.current_connection.read(129, 128)
                
                while len(data) < 0:
                    data = self.current_connection.read(129, 128)
                    
                msg = data
                msg0 = '<<<|: '
                for i in msg:
                    strtmp = str(hex(i))[2:]
                    if len(strtmp) == 1:
                        msg0 += '0' + str(hex(i))[2:] + ' '
                    if len(strtmp) == 2:
                        msg0 += str(hex(i))[2:] + ' '    
                count += 1
                # check for errors in the response, probably not devices in the antenna
                # or the error with the antenna tunning
                if data[2] == 8 or data[2] == 9:
                    if data[5] == 132:
                        print(msg0 + ' | Antenna warning!')
                        return []
                    if data[5] == 1:
                        print(msg0 + ' | No devices found, ' + str(count) + ' out of ' + str(self.com_attempts))
                        data = []
                else:
                    print(msg0)
                    return data
                if count == self.com_attempts: return[]
                time.sleep(0.5)
            return data
        return []
        
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def get_inventory(self):
        if not self.active_flag:
            print('NeuroLux PDC box not connected.')
            return 0
        msg = [2,0,9,255,176,1,0]
        data = self.send(msg)
        UDID = []
        if len(data) > 0:
            n = data[6]
            print('\n' + str(n) + ' NFC devices were found')
            print('- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -')
            print('Index\t\t  UDID')
            print('- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -')
                   
            for i in range(n):
                udid = data[(9+10*(i)):(9+10*(i)+8)]
                msg0 = ' ' + str(i+1) + '\t'
                msg1 = ' or '
                for j in range(8):
                    strtmp0 = str(hex(udid[j]))[2:]
                    if len(strtmp0) == 1: msg0 += '0' + strtmp0
                    else: msg0 += strtmp0
                    if j < 7: msg0 += '-'
                    
                    strtmp1 = str(udid[j])
                    if len(strtmp1) == 1: msg1 += '00' + strtmp1
                    elif len(strtmp1) == 2: msg1 += '0' + strtmp1
                    else: msg1 += strtmp1
                    if j < 7: msg1 += '-'
                UDID.append(udid)  
                
            print(msg0 + msg1)
            self.NFCdev_UDIDs = UDID

            
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def isNFCselected(self):
        if not self.NFCdev_UDIDs:
            if not self.NFCdev_UDID:
                print('Run inventory first or input a device ID manually.')
                return 0
            else:
                self.NFCdev_UDIDs = self.NFCdev_UDID
                return 1
        if not self.NFCdev_UDID:
            self.NFCdev_UDID = self.NFCdev_UDIDs[0]
            print('Default NFC index = 1 selected')
            return 1
        return 1
    
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def read(self,mode):
        if self.isNFCselected() == 0: ## Check if devices are in memory
            return
        blck_address = self.modestr2address(mode)
        
        # If the option is check the mode
        if 'MODE' in mode:
            msg = [2,0,19,255,176,35,1]
            msg.extend(self.NFCdev_UDID)
            msg.extend([blck_address,1])
            data = self.send(msg)

            self.NFCdev_acknowledge = 0
            if len(data) > 12:
                self.NFCdev_indicator = data[10]
                self.NFCdev_channel = data[11]
                self.NFCdev_mode = data[12]
                self.NFCdev_acknowledge = 1
                stringout = 'Current mode: ' + self.modenum2str(data[12],data[11])
                
                if data[10] == 1:
                    stringout = stringout + ' and Indicator ON'
                else:        
                    stringout = stringout + ' and Indicator OFF'
                mode = self.modenum2str(self.NFCdev_mode,self.NFCdev_channel)
                blck_address = self.modenum2address(self.NFCdev_mode,self.NFCdev_channel)
                print(stringout)
            else: return

        # Read the specific mode
        msg = [2,0,19,255,176,35,1]
        msg.extend(self.NFCdev_UDID)
        msg.extend([blck_address,1])
        data = self.send(msg)
        self.NFCdev_acknowledge = 0
        if len(data) > 12:
            self.NFCdev_T1 = data[9]*256+data[10]
            self.NFCdev_DC1 = math.floor(100*(data[11]*256+data[12])/self.NFCdev_T1)
            self.NFCdev_acknowledge = 1
            stringout = (mode + ' with T = '+ str(self.NFCdev_T1) + ' ms @ ' + str(self.NFCdev_DC1) + '%')

        # Read the intensity value
        msg = [2,0,19,255,176,35,1]
        msg.extend(self.NFCdev_UDID)
        msg.extend([blck_address+1,1])
        data = self.send(msg)
        self.NFCdev_acknowledge = 0
        if len(data) > 12:
            self.NFCdev_T2 = data[10]*256+data[11]
            self.NFCdev_DC2 = data[12]
            self.NFCdev_acknowledge = 1
            stringout = stringout + ' and ' + str(self.NFCdev_DC2) + '% intensity.'
        print(stringout)

            
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Turn off LEDs
    def off(self):
        if self.isNFCselected() == 0: ## Check if devices are in memory
            return
        msg = [2,0,24,255,176,36,1]
        msg.extend(self.NFCdev_UDID)
        msg.extend([0,1,4,0,self.NFCdev_indicator,0,0])
        data = self.send(msg)
        
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Turn on a particular channel given by the string channel
    def on(self,channel):
        if self.isNFCselected() == 0: ## Check if devices are in memory
            return

        [channel,mode] = self.modestr2state(channel)
        msg = [2,0,24,255,176,36,1]
        msg.extend(self.NFCdev_UDID)
        msg.extend([0,1,4,0,self.NFCdev_indicator,channel,mode])
        data = self.send(msg)
        self.NFCdev_acknowledge = 0
        if len(data) > 1:
            self.NFCdev_mode = mode
            self.NFCdev_channel = channel
        
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Set the blinking parameters on the device
    def set_blinking(self,channel,T,DC):
        if self.isNFCselected() == 0: ## Check if devices are in memory
            return
        channel_address = self.modestr2address(channel)
        
        DC = math.floor(T*DC/100)
        [T01,T02] = [(T>>8)&0xFF, T&0xFF]
        [DC01,DC02] = [(DC>>8)&0xFF, DC&0xFF]
        msg = [2,0,24,255,176,36,1]
        msg.extend(self.NFCdev_UDID)
        msg.extend([channel_address,1,4,T01,T02,DC01,DC02])
        data = self.send(msg)
        self.NFCdev_acknowledge = 0
        if len(data) > 0:
            self.NFCdev_acknowledge = 1

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Sets intensity value. If it is above 100% cap it to 100%.
    def set_intensity(self,channel,I):
        if self.isNFCselected() == 0: ## Check if devices are in memory
            return
        if I > 100:
            print('Non valid intensity, value reset to 100%')
            I = 100
            
        channel_address = self.modestr2address(channel)+1
        msg = [2,0,24,255,176,36,1]
        msg.extend(self.NFCdev_UDID)
        msg.extend([channel_address,1,4])
        msg.extend([0,1,244,I])
        data = self.send(msg)
        self.NFCdev_acknowledge = 0
        if len(data) > 0:
            print('Intensity on ' + channel + ' updated.')
            self.NFCdev_acknowledge = 1
            
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Functions not oriented to the NFC device, but indirectly
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
#  Turn indicator on/off
    def indicator(self,indicator):
        if self.isNFCselected() == 0: ## Check if devices are in memory
            return
        
        msg = [2,0,24,255,176,36,1]
        msg.extend(self.NFCdev_UDID)
        msg.extend([0,1,4])
        msg.extend([0,indicator,self.NFCdev_channel,self.NFCdev_mode])
        data = self.send(msg)
        
        # If ok, updatre general parameter
        self.NFCdev_acknowledge = 0
        if len(data) > 0:
            if indicator == 1:
                print('Indicator LED turned on.')
            else:
                print('Indicator LED turned off.')
            self.NFCdev_acknowledge = 1
            self.NFCdev_indicator = indicator
        
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Selects the NFC device based on it UDID, if it is zero, it gives
# zeros as a way to do demo
    def NFCdevice_select(self,index):
        if index == 0:
            self.UDID = [0,0,0,0,0,0,0,0]
            return
        
        if not self.NFCdev_UDIDs:
            if not self.NFCdev_UDID:
                print('Run inventory first')
                return
            else:
                self.NFCdev_UDIDs = self.NFCdev_UDID
        else:
            self.NFCdev_UDID = self.NFCdev_UDIDs[index-1]
            
        if len(self.NFCdev_UDIDs) < index:
            print('That device index is not in the inventory')
            return
        
        print('\nNFC device selected: ' + "-".join(str(hex(x))[2:] for x in self.NFCdev_UDID ))
        
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def printtolog(self, value):
        self.output.append(str(value))
        
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def modestr2address(self,mode):
        switcher = {
            'MODE':0,
            'CH1':1,
            'CH2':3,
            'CH3':5,
            'CH4':7,
            'CH1-CH2-IN':11,
            'CH1-CH3-IN':11,
            'CH1-CH4-IN':11,
            'CH2-CH3-IN':11,
            'CH2-CH4-IN':11,
            'CH3-CH4-IN':11,
            'CH1-CH2-OUT':9,
            'CH1-CH3-OUT':9,
            'CH1-CH4-OUT':9,
            'CH2-CH3-OUT':9,
            'CH2-CH4-OUT':9,
            'CH3-CH4-OUT':9
            }
        return switcher.get(mode,'Error: that option is not valid.')

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Converts mode number to address so it can send the corrent memory
# location to the reader
    def modenum2address(self,mode,channel):
        channelindex = [1, 3, 0, 5, 0, 0, 0, 7, 0, 0, 0, 0]
        if mode == 0:
            data = channelindex[channel-1]
        elif mode == 1:
            data = 11
        elif mode == 17:
            data = 9
        else:
            print('Mode is wrong.')
        return data
    
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Converts mode in number form to string, for logging purposes
    def modenum2str(self,mode,channel):
        switcher = {
            0:'OFF',
            1:'CH1',
            2:'CH2',
            4:'CH3',
            8:'CH4',
            3:'CH1-CH2',
            5:'CH1-CH3',
            6:'CH2-CH3',
            9:'CH1-CH4',
            10:'CH2-CH4',
            12:'CH3-CH4'
            }
        if mode == 0:
            return switcher.get(channel,'Error: that option is not valid.')
        elif mode == 1:
            return switcher.get(channel,'Error: that option is not valid.') + '-OUT'
        elif mode == 17:
            return switcher.get(channel,'Error: that option is not valid.')  + '-IN'
        else:
            print('Error: Mode number to string convertion failed')
            return 

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Converts the string mode into a state [channel, mode]
    def modestr2state(self,mode):
        data = [0, 0]
        switcher = {
            'MODE':0,
            'CH1':1,
            'CH2':2,
            'CH3':4,
            'CH4':8,
            'CH1-CH2-IN':3,
            'CH1-CH3-IN':5,
            'CH1-CH4-IN':9,
            'CH2-CH3-IN':6,
            'CH2-CH4-IN':10,
            'CH3-CH4-IN':12,
            'CH1-CH2-OUT':3,
            'CH1-CH3-OUT':5,
            'CH1-CH4-OUT':9,
            'CH2-CH3-OUT':6,
            'CH2-CH4-OUT':10,
            'CH3-CH4-OUT':12
            }
        data[0] = switcher.get(mode,'Error: that mode is not valid.')
        if '-IN' in mode:
            data[1] = 17
        if '-OUT' in mode:
            data[1] = 1       
        return data
    
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
    def CRC16(self,msg):
        crc_poly = int('8408',16)
        crc = int('FFFF',16)
        for i in msg:
            crc = crc ^ i
            for j in range(8):
                if crc & 1:
                    crc = (crc >> 1) ^ crc_poly
                else:
                    crc = crc >> 1
        data = hex(crc)[2:]
        data = '0'*(4-len(data))+data
        data = [int(data[2:],16), int(data[:2],16)]
        msg.extend(data)
        return msg;





                    
            
