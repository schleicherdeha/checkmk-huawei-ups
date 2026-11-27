# Checkmk Huawei UPS Monitoring

A Checkmk SNMP monitoring plugin for Huawei UPS2000 and compatible UPS systems, including the Woehrle WI-KM-6K equipped with a Huawei SNMP management card.

The plugin combines Huawei-specific MIBs and the standard RFC 1628 UPS-MIB to provide comprehensive UPS monitoring.

## Compatibility

| Component | Tested configuration |
|---|---|
| Checkmk | 2.5.0p11 |
| UPS | Woehrle WI-KM-6K |
| SNMP card | Huawei UPS2000 |
| SNMP protocol | SNMP v2c |
| UPS configuration | Single-phase |
| Plugin API | Checkmk Agent Based API v2 |

Other Huawei UPS2000 models may work but have not been tested.

## Monitored services

The plugin automatically discovers 11 UPS-specific services.

| Service | Description |
|---|---|
| Huawei UPS Operating Mode | Mains, battery, bypass and other operating modes |
| Huawei UPS Battery State | Battery status and charging mode |
| Huawei UPS Active Alarms | Huawei and RFC 1628 active alarm counts |
| Huawei UPS Battery Capacity | Remaining battery charge and estimated runtime |
| Huawei UPS Battery Voltage | Battery voltage in V |
| Huawei UPS Input Voltage | Input voltage in V |
| Huawei UPS Input Frequency | Input frequency in Hz |
| Huawei UPS Output Voltage | Output voltage in V |
| Huawei UPS Output Frequency | Output frequency in Hz |
| Huawei UPS Output Current | Output current in A |
| Huawei UPS Output Load | UPS load in percent |

Checkmk may additionally discover its standard SNMP Info and Uptime services.

## Monitoring thresholds

The following thresholds are currently defined in the plugin.

| Parameter | WARN | CRIT |
|---|---|---|
| Battery capacity | ≤ 95% | ≤ 90% |
| Output load | ≥ 85% | ≥ 90% |
| Operating mode | Booster / Reducer | Battery / Bypass / No output |
| Battery state | — | Unknown / Low / Depleted / Disconnected |
| Active alarms | — | One or more active alarms |

Missing or invalid mandatory measurements are reported as UNKNOWN.

Voltage, frequency and current measurements are collected without predefined alarm thresholds.

## Installation

### Using the Checkmk Extension Package (MKP)

1. Download the latest MKP file from the [Releases](https://github.com/schleicherdeha/checkmk-huawei-ups/releases) section.
2. Open Checkmk.
3. Navigate to **Setup → Maintenance → Extension packages**.
4. Upload and enable the MKP file.
5. Create or configure the UPS host.
6. Run service discovery.
7. Accept the discovered services and activate the changes.

### Manual installation

Copy `huawei_ups/agent_based/huawei_ups.py` into the following directory within your Checkmk site:

```
~/local/lib/python3/cmk_addons/plugins/huawei_ups/agent_based/
```

Run service discovery as the Checkmk site user:

```
cmk --debug -vI --no-cache <hostname>
```

Check the discovered services:

```
cmk --debug -v --no-cache <hostname>
```

Activate the monitoring configuration.

## Host configuration

- Configure the IP address of the UPS SNMP management card.
- Disable Checkmk agent and API integrations for the host.
- Enable SNMP monitoring.
- Configure the appropriate SNMP credentials.
- Ensure that the Checkmk server is authorized to access the SNMP management card.
- Run service discovery.

No additional monitoring rules are required.

## SNMP detection

The plugin automatically detects devices reporting the following SNMP system object ID:

```
.1.3.6.1.4.1.2011.6.174.4.1.2.4
```

The following MIB namespaces are used:

- Huawei UPS-MIB: `.1.3.6.1.4.1.2011.6.174`
- RFC 1628 UPS-MIB: `.1.3.6.1.2.1.33`

No additional MIB files need to be installed on the Checkmk server.

## Known limitations

- Only the documented single-phase UPS configuration has been tested.
- Estimated battery runtime and battery temperature may not be available on all devices.
- Invalid SNMP measurement values are filtered.
- Battery charge does not represent the actual battery health or remaining battery lifetime.
- Monitoring thresholds are currently hardcoded and cannot be configured through Checkmk rulesets.
- Alarm behavior during an actual power outage has not yet been verified.
- Compatibility with other Checkmk versions and UPS models has not yet been verified.

## Contributing

Bug reports, compatibility reports and pull requests are welcome.

When reporting an issue, please include your Checkmk version, UPS model, SNMP card model and relevant SNMP output. Remove any confidential information before submitting.

## Disclaimer

This plugin is an independent community project and is not officially affiliated with Huawei, Woehrle or Checkmk.

The plugin is provided without warranty and should not be used as the sole means of monitoring critical power infrastructure.

## License

MIT License. See [LICENSE](LICENSE) for details.

## Maintainer

DEHA IT

https://github.com/schleicherdeha
