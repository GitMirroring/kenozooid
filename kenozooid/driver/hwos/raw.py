#
# Kenozooid - dive planning and analysis toolbox.
#
# Copyright (C) 2009-2022 by Artur Wroblewski <wrobell@riseup.net>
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

import btzen
from .parser import COMMANDS, dive_headers_data, parse_header, to_int

import logging

logger = logging.getLogger(__name__)

async def read_data(drv):
    """
    Fetch raw data from hwOS based dive computer.

    :param drv: hwOS dive computer driver.

    .. seealso:: `HWOSDataParser.dump`
    """
    async with btzen.connect([drv._device]):
        try:
            await drv.start()
            data = [await drv.read_data(b, n) for b, n in COMMANDS]
            assert len(data) == 3

            header_data = data[2]
            assert len(header_data) == 65536, [len(v) for v in data]

            # header contains size of raw data of a dive profile, and needs
            # to be parsed before reading raw data of a dive profile
            headers = [parse_header(v) for v in dive_headers_data(header_data)]
            profiles = await dive_profiles(drv, headers)
            data.extend(profiles)

            return b''.join(data)
        except Exception as ex:
            logger.exception('Failed to fetch data: %s')
            raise
        finally:
            try:
                await drv.stop()
            except:
                logger.exception('Cannot stop driver %s')

async def dive_profiles(drv, headers):
    """
    Read raw data of all dive profiles.

    :param drv: hwOS OSTC dive computer driver.
    :param headers: List of dive headers (parsed data).
    """
    return [await dive_profile(drv, k, h) for k, h in enumerate(headers) if k < 216]

async def dive_profile(drv, dive_no, header):
    """
    Read dive profile raw data of a single dive.

    :param drv: hwOS OSTC dive computer driver.
    :param dive_no: Dive number.
    :param header: Dive header.
    """
    size = header.size
    logger.info('fetching dive no={}, datetime={}, size={}'.format(
        dive_no, header.datetime, size
    ))
    # dive profile data includes header data, so add 256
    dp_size = size + 256 - 3
    data = await drv.read_data(b'\x66', dp_size, params=bytes([dive_no]))

    head = data[:256]
    profile = data[256:]

    assert head[:2] == b'\xfa\xfa', head[:2]
    assert head[-2:] == b'\xfb\xfb', head[-2:]
    assert size == to_int(profile[:3])
    assert profile[-2:] == b'\xfd\xfd', profile[-2:]

    return profile

# vim: sw=4:et:ai
