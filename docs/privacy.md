# Privacy and data handling

This page describes what the `tzm1026_manager` integration stores and how it
is exposed. It is based on the code in this repository, not on a security
audit or a legal privacy assessment.

## Data stored by the integration

Home Assistant's config entry stores the integration settings, including the
selected ESPHome `device_id`, sidebar settings, `require_admin`, the history
retention period, and the maximum record count.

The manager persists two collections through Home Assistant's `Store` helper
under the storage key `tzm1026_manager` (normally
`<config>/.storage/tzm1026_manager`):

- **People:** a stable internal person ID, the display name, and the finger
  IDs assigned to that person.
- **Scan history:** timestamp, event kind (`match`, `no_match`, `lockout`, or
  `enrolled`), and the finger ID when one exists.

Display names in history are resolved from the current people mapping when the
panel is opened. The integration does not store fingerprint images, fingerprint
templates, or biometric feature data. It stores only the module's numeric IDs
and the surrounding metadata described above.

## Retention and deletion

- Default retention: **90 days**.
- Default maximum history size: **1,000 records**.
- The options flow permits 1-3,650 retention days and 100-5,000 records.
- Records older than the retention period and records above the configured
  maximum are pruned when data is loaded, when a new record is added, and when
  settings are updated.
- Clearing history (`records_clear`) removes all scan-history records.
- Deleting a person removes that person's name and finger-ID assignments but
  does not erase existing history records. Those records keep their finger ID
  and timestamp, and their name becomes unresolved unless the ID is assigned
  again.
- Unassigning a finger ID removes it from the people mapping; it does not
  delete old history.

## Access and transport

- The sidebar panel is always registered at `/tzm1026-manager`; the option
  controls whether it appears in the sidebar.
- `require_admin` defaults to **true**. The commands that return people,
  history, or settings, and all mutation commands, require an Home Assistant
  administrator.
- The panel configuration command is intentionally available without the
  admin decorator so the panel can render for users allowed to open it. Its
  response contains the selected device ID, device name, and entity IDs only;
  it does not contain people or history data.
- The integration uses Home Assistant's authenticated WebSocket connection and
  exposes its frontend files through Home Assistant's HTTP static path. It does
  not call an external web service in the code in this repository.
- Transport encryption and network exposure depend on the Home Assistant and
  ESPHome configuration. No encryption or network-isolation guarantee is made
  by this project.

## Backups and logs

Home Assistant backups include the integration's storage file, so backups may
contain person names, finger IDs, and scan history. Protect backups accordingly.

The integration's application logging in this repository does not intentionally
log person names or finger IDs. A setup warning can include the configured
ESPHome device ID and the names of missing entity roles.

## Security reporting

See [SECURITY.md](../SECURITY.md) for reporting guidance and limitations.
