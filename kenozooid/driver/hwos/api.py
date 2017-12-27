#
# Kenozooid - dive planning and analysis toolbox.
#
# Copyright (C) 2009-2017 by Artur Wroblewski <wrobell@riseup.net>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#

"""
Implementation of Kenozooid driver API for hwOS family dive computers.
"""

import asyncio
import btzen
import logging

import kenozooid.component as kc
from kenozooid.driver import DeviceDriver, DataParser, DeviceError
from .parser import raw_data
from .raw import read_data

logger = logging.getLogger(__name__)

MODEL = {
    0x0a: 'OSTC 3',
    0x1a: 'OSTC 3+',
    0x13: 'OSTC 3+',
    0x05: 'OSTC cR ',
    0x07: 'OSTC cR ',
    0x12: 'OSTC Sport',
    0x13: 'OSTC Sport',
    0x11: 'OSTC 2 ',
    0x13: 'OSTC 2 ',
    0x1B: 'OSTC 2 ',
}

@kc.inject(DeviceDriver, id='hwos', name='hwOS Driver', models=('OSTC 2',))
class HWOSDriver:
    """
    Driver for hwOS family OSTC dive computers.
    """
    def __init__(self, port):
        self._device = btzen.Serial(port)

    async def connect(self):
        await self._device.connect()

    async def start(self):
        await self._device.write(b'\xbb')
        value = await self._device.read(2)
        assert value == b'\xbb\x4d'

    async def read_data(self, cmd, n):
        await self._device.write(cmd)

        # read echo, read data, read 0x4d
        value = await self._device.read(n + 2)
        return value[1:-1]

    async def close(self):
        await self._device.write(b'\xff')
        self._device.close()
        

    @staticmethod
    def scan(port=None):
        """
        Look for hwOS based dive computer connected via Bluetooth.

        NOTE: Just connects to a dive computer using given MAC address.

        :param port: Bluetooth MAC address of a dive computer.
        """
        drv = HWOSDriver(port)
        logger.debug('connected hwos based ostc {}'.format(port))
        yield drv

@kc.inject(DataParser, id='hwos', data=('gas',))
class HWOSDataParser(object):
    """
    Dive data parser for hwOS dive computer.

    The data format is

    - version and identity, command 0x69, 64 bytes
    - hardware and features, command 0x60, 5 bytes
    - dive headers, comman 0x61, 65536 bytes
    - dive profiles, command 0x66, variable size depends on dive headers
    """
    def dump(self):
        """
        Download hwOS based dive computer raw data.
        """
        loop = asyncio.get_event_loop()
        data = loop.run_until_complete(read_data(self.driver))
        return data

    def version(self, data):
        data = raw_data(data)
        ver1, ver2 = data.version[2:4]
        dsc = data.features[1]
        model = MODEL.get(dsc, 'OSTC hwOS')
        logger.debug('descriptor 0x{:x} -> model {}'.format(dsc, model))
        return '{} {}.{:02}'.format(model, ver1, ver2)

    def dives(self, dump):
        """
        Convert dive data into UDDF format.
        """
        return []

# vim: sw=4:et:ai
