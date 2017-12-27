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
Raw data reader for hwOS OSTC dive computer.
"""

import logging

logger = logging.getLogger(__name__)

COMMANDS = (
    (b'\x69', 64),
    (b'\x60', 5),
    (b'\x61', 65536),
)

async def read_data(drv):
    """
    Fetch raw data from hwOS based dive computer.

    :param drv: hwOS dive computer driver.

    .. seealso:: `HWOSDataParser.dump`
    """
    await drv.connect()
    try:
        await drv.start()
        data = [await drv.read_data(b, n) for b, n in COMMANDS]
        return b''.join(data)
    finally:
        await drv.close()

# vim: sw=4:et:ai
