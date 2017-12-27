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
Data parser for hwOS family OSTC dive computers driver.
"""

import logging
from itertools import accumulate
from collections import namedtuple

logger = logging.getLogger(__name__)

COMMANDS = (
    (b'\x69', 64),     # version identity
    (b'\x60', 5),      # hardware + features
    (b'\x61', 65536),  # dive headers
)

RawData = namedtuple('Data', ['version', 'features', 'headers'])
RawData.__doc__ = """
Raw data fetched from a hwOS family OSTC dive computer.
"""

def raw_data(data):
    cmd_len = [n for _, n in COMMANDS]
    item_range = list(accumulate([0] + cmd_len))
    item_range = zip(item_range[:-1], item_range[1:])

    items = (data[j:k] for j, k in item_range)
    result = RawData(*items)
    assert all(len(item) == n for n, item in zip(cmd_len, result))
    return result

# vim: sw=4:et:ai
