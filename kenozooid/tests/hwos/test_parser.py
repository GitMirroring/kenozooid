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
Unit tests for parser of driver for hwOS family of OSTC dive computers.
"""

from kenozooid.driver.hwos.parser import RawData, model_version

def test_model_version():
    """
    Test getting model and version.
    """
    data = RawData(b'\x00\x01\x0a\x23', b'\x00\x1b', b'')
    model, major, minor =  model_version(data)
    assert 'OSTC 2' == model
    assert 10 == major
    assert 35 == minor

# vim: sw=4:et:ai
