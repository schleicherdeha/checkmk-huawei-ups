#!/usr/bin/env python3
from cmk.agent_based.v2 import (
    CheckPlugin, Metric, Result, Service, SNMPSection, SNMPTree, State, equals,
)

# Scalar OIDs and table cells for the verified single-phase UPS2000.
FIELDS = (
    ('mode', '1.3.6.1.2.1.33.1.4.1.0', 1, 1, 7),
    ('battery', '1.3.6.1.2.1.33.1.2.1.0', 1, 1, 4),
    ('seconds', '1.3.6.1.2.1.33.1.2.2.0', 1, 0, 2147483647),
    ('charge_mode', '1.3.6.1.4.1.2011.6.174.1.2.101.1.3.1', 1, 1, 6),
    ('charge', '1.3.6.1.4.1.2011.6.174.1.6.100.1.3.1', 1, 0, 100),
    ('battery_voltage', '1.3.6.1.4.1.2011.6.174.1.6.100.1.1.1', 10, 0, 20000),
    ('runtime', '1.3.6.1.4.1.2011.6.174.1.6.100.1.4.1', 1, 0, 172800),
    ('temperature', '1.3.6.1.4.1.2011.6.174.1.6.100.1.6.1', 10, -200, 800),
    ('load', '1.3.6.1.4.1.2011.6.174.1.4.100.1.14.1', 10, 0, 5000),
    ('input_voltage', '1.3.6.1.4.1.2011.6.174.1.3.100.1.1.1', 10, 0, 10000),
    ('input_frequency', '1.3.6.1.4.1.2011.6.174.1.3.100.1.4.1', 100, 0, 10000),
    ('output_voltage', '1.3.6.1.4.1.2011.6.174.1.4.100.1.1.1', 10, 0, 10000),
    ('output_frequency', '1.3.6.1.4.1.2011.6.174.1.4.100.1.7.1', 100, 0, 10000),
    ('output_current', '1.3.6.1.4.1.2011.6.174.1.4.100.1.4.1', 10, 0, 10000),
    ('alarms', '1.3.6.1.4.1.2011.6.174.1.12.2.0', 1, 0, 8000),
    ('rfc_alarms', '1.3.6.1.2.1.33.1.6.1.0', 1, 0, 4294967294),
)

def parse_huawei_ups(tables):
    section = {}
    for (name, _, divisor, low, high), table in zip(FIELDS, tables):
        try:
            raw = int(table[0][0])
            section[name] = raw / divisor if low <= raw <= high else None
        except (ValueError, TypeError, IndexError):
            section[name] = None
    return section

snmp_section_huawei_ups = SNMPSection(
    name='huawei_ups',
    detect=equals('.1.3.6.1.2.1.1.2.0', '.1.3.6.1.4.1.2011.6.174.4.1.2.4'),
    fetch=[SNMPTree(base='.' + oid.rsplit('.', 1)[0], oids=[oid.rsplit('.', 1)[1]]) for _, oid, *_ in FIELDS],
    parse_function=parse_huawei_ups,
)

MEASUREMENTS = {
    'Battery Capacity': ('charge', 'battery_capacity', '%', (95, 90), True),
    'Battery Voltage': ('battery_voltage', 'voltage', 'V', None, False),
    'Output Load': ('load', 'out_load', '%', (85, 90), False),
    'Input Voltage': ('input_voltage', 'voltage', 'V', None, False),
    'Input Frequency': ('input_frequency', 'frequency', 'Hz', None, False),
    'Output Voltage': ('output_voltage', 'voltage', 'V', None, False),
    'Output Frequency': ('output_frequency', 'frequency', 'Hz', None, False),
    'Output Current': ('output_current', 'current', 'A', None, False),
}

def discover_huawei_ups(section):
    for item in ('Operating Mode', 'Battery State', 'Active Alarms', *MEASUREMENTS):
        yield Service(item=item)

def check_huawei_ups(item, section):
    if item == 'Operating Mode':
        state, label = {1:(State.UNKNOWN,'Other'), 2:(State.CRIT,'No output'), 3:(State.OK,'On mains'), 4:(State.CRIT,'Bypass'), 5:(State.CRIT,'On battery'), 6:(State.WARN,'Booster'), 7:(State.WARN,'Reducer')}.get(section.get('mode'), (State.UNKNOWN,'Output source unavailable'))
        yield Result(state=state, summary=label)
        if section.get('mode') == 5 and section.get('seconds') is not None:
            yield Result(state=State.OK, summary=f"On battery for {section['seconds']:.0f} s")
    elif item == 'Battery State':
        state, label = {1:(State.CRIT,'Battery unknown or disconnected'), 2:(State.OK,'Battery normal'), 3:(State.CRIT,'Battery low'), 4:(State.CRIT,'Battery depleted')}.get(section.get('battery'), (State.UNKNOWN,'Battery status unavailable'))
        yield Result(state=state, summary=label)
        mode = section.get('charge_mode')
        label = {1:'No battery connected',2:'Idle',3:'Sleep',4:'Float charging',5:'Boost charging',6:'Discharging'}.get(mode,'Charging state unavailable')
        yield Result(state=State.CRIT if mode == 1 else State.UNKNOWN if mode not in range(1,7) else State.OK, summary=label)
    elif item == 'Active Alarms':
        for key, label in [('alarms','Huawei'), ('rfc_alarms','RFC1628')]:
            value = section.get(key)
            yield Result(state=State.UNKNOWN if value is None else State.CRIT if value else State.OK, summary=f'{label}: unavailable' if value is None else f'{label}: {value:.0f} active alarms')
    elif item in MEASUREMENTS:
        key, metric, unit, levels, lower = MEASUREMENTS[item]
        value = section.get(key)
        if value is None:
            yield Result(state=State.UNKNOWN, summary='Measurement unavailable or invalid')
            return
        state = State.OK
        if levels:
            warn, crit = levels
            if (value <= crit if lower else value >= crit):
                state = State.CRIT
            elif (value <= warn if lower else value >= warn):
                state = State.WARN
        yield Result(state=state, summary=f'{value:.2f} {unit}')
        yield Metric(metric, value, levels=levels if levels and not lower else None)
        if item == 'Battery Capacity':
            runtime = section.get('runtime')
            yield Result(state=State.OK, summary='Runtime unavailable' if runtime is None else f'Estimated runtime: {runtime:.0f} s')
            temp = section.get('temperature')
            if temp is not None:
                yield Result(state=State.OK, summary=f'Battery temperature: {temp:.1f} °C')
    else:
        yield Result(state=State.UNKNOWN, summary='Unknown service item')

check_plugin_huawei_ups = CheckPlugin(
    name='huawei_ups', service_name='Huawei UPS %s',
    discovery_function=discover_huawei_ups, check_function=check_huawei_ups,
)
