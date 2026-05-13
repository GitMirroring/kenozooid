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
Dive computer functionality.
"""

from datetime import datetime
from functools import partial
import lxml.etree as et
import logging
import re

import kenozooid.component as kc
import kenozooid.data as kd
import kenozooid.flow as kf
import kenozooid.uddf as ku

log = logging.getLogger('kenozooid.dc')

RE_VERSION = re.compile(r' \d+\.\d+$')

def backup(drv_name, port, fout):
    """
    Backup dive computer data.

    :Parameters:
     drv_name
        Dive computer driver name.
     port
        Dive computer port.
     fout
        Output file.
    """
    drv = _mem_dump(drv_name, port)
    data = drv.dump()

    _save_dives(drv, datetime.now(), data, fout)


def convert(drv_name, fin, fout):
    """
    Convert binary dive computer data into UDDF.

    :Parameters:
     drv_name
        Dive computer driver name.
     fin
        Binary dive computer data file name.
     fout
        Output file.
    """
    drv = _mem_dump(drv_name)
    with open(fin, 'rb') as f:
        data = f.read()
        _save_dives(drv, datetime.now(), data, fout)


def extract_dives(fin, fout):
    """
    Extract dives from dive computer dump data.

    :Parameters:
     fin
        UDDF file with dive computer raw data.
     fout
        Output file.
    """
    xp_dc = ku.XPath('//uddf:divecomputerdump')
    
    din = et.parse(fin)
    nodes = xp_dc(din)
    if not nodes:
        raise ValueError('No dive computer dump data found in {}'
                .format(fin))

    assert len(nodes) == 1

    dump = ku.dump_data(nodes[0])

    log.debug('dive computer dump data found: ' \
            '{0.dc_id}, {0.dc_model}, {0.datetime}'.format(dump))

    model = RE_VERSION.sub('', dump.dc_model)
    drv = _mem_dump(model)
    _save_dives(drv, dump.datetime, dump.data, fout)


def _mem_dump(name, port=None):
    """
    Find data parser device driver.

    :Parameters:
     name
        Dive computer driver name.
     port
        Dive computer port.
    """
    from kenozooid.driver import DataParser, find_driver

    drv = find_driver(DataParser, name, port)
    if drv is None:
        raise ValueError('Device driver {} does not support data parsing'
            .format(name))
    return drv


def _save_dives(drv, time, data, fout):
    """
    Convert raw dive computer data into UDDF format and store it in output
    file.

    :Parameters:
     drv
        Dive computer driver used to parse raw data.
     time
        Time of raw dive computer data fetch.
     data
        Raw dive computer data.
     fout
        Output file.
    """
    model = drv.version(data)
    dc_id = ku.gen_id(model)
    log.debug('dive computer version {}'.format(model))

    # convert raw data into dive data and store in output file
    bdata = kd.BinaryData(datetime=time, data=data)
    
    eq = ku.create_dc_data(dc_id, model)
    dump = ku.create_dump_data(dc_id=dc_id, datetime=time, data=data)

    p = kc.params(drv.__class__)
    dives = list(kf.pipe(
        drv.dives(bdata),
        kd.sort_dives,
        kd.uniq_dives,
    ))
    if 'gas' in p['data']:
        log.debug('extract gas mix')
        # unique gas mix list
        gas_mixes = {s.gas.id: s.gas for d in dives for s in d.profile if s.gas}
        gas_mixes = [ku.create_gas(g) for g in gas_mixes.values()]
    else:
        gas_mixes = None

    ku.save(
        ku.create_uddf(
            equipment=eq,
            dives=ku.create_dives(dives, equipment=(dc_id,)),
            dump=dump,
            gases=gas_mixes
        ),
        fout
    )

# vim: sw=4:et:ai
