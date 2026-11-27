# Changelog

All notable changes to this project will be documented in this file.

This project follows Semantic Versioning.

## [1.0.0] - 2026-11-27

### Added

- Initial public release.
- Support for Huawei UPS2000 SNMP management cards.
- Verified compatibility with the Woehrle WI-KM-6K UPS.
- Automatic SNMP device detection.
- Integration of Huawei-specific and RFC 1628 UPS-MIB data.
- Automatic discovery of 11 UPS-specific monitoring services.
- Monitoring of mains, battery and bypass operation.
- Battery capacity, battery status and charging mode monitoring.
- Input and output voltage and frequency monitoring.
- Output current and load monitoring.
- Active alarm monitoring.
- Performance metrics for historical graphing.
- Filtering of invalid SNMP measurement values.
- Checkmk Extension Package (MKP) distribution.

### Compatibility

- Tested with Checkmk 2.5.0p11.
- Uses Checkmk Agent Based API v2.
- Tested with a single-phase UPS using SNMP v2c.

### Known limitations

- Monitoring thresholds are hardcoded.
- Battery runtime and temperature depend on valid SNMP data.
- Actual battery health cannot be determined from charge capacity alone.
- Alarm behavior during a power outage has not yet been verified.
- Other UPS models and Checkmk versions have not yet been tested.
