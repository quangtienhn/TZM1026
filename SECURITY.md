# Security policy

## Project status

This repository is a private, pre-release project. There is no public release,
supported release line, bug bounty, or response-time commitment. The project has
not had an independent security audit.

## Reporting a vulnerability

Do not open a public report containing credentials, production configuration,
fingerprint data, person names, or other sensitive data.

If GitHub private vulnerability reporting is enabled for this repository, use
it. Otherwise, contact the repository owner through GitHub and provide only the
minimum information needed to reproduce the issue. Do not include live secrets
or personal data.

Useful reports describe the affected file or workflow, the impact, the version
or commit tested, and a minimal reproduction with sanitized data.

## Scope

In scope:

- the Home Assistant integration in `custom_components/tzm1026_manager/`;
- the ESPHome component in `esphome/components/tzm1026/`;
- the panel and WebSocket commands shipped by this repository.

Out of scope for this project:

- vulnerabilities in Home Assistant, ESPHome, or their dependencies; report
  those to the respective upstream projects;
- physical access to the fingerprint module or the host running Home Assistant;
- issues that require exposing secrets or personal data in a report.

## Security expectations

This project does not claim encryption, network isolation, or tamper resistance
beyond what the deployed Home Assistant and ESPHome configuration provide.
Review [docs/privacy.md](docs/privacy.md) for stored data, access controls, and
backup considerations.
