// FHIR R4 synthetic integration lab. No server, external credentials or patient data.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import { indexStructureDefinitionBundle, indexSearchParameterBundle, validateResource } from '@medplum/core';
import { readJson } from '@medplum/definitions';
import { MockClient } from '@medplum/mock';

globalThis.fetch = () => { throw new Error('External fetch disabled'); };
const here = path => new URL(path, import.meta.url);
const system = 'https://example.org/appointments';
const callSystem = 'https://example.org/calls';
const room = { type: 'Location', identifier: { system: 'https://example.org/locations', value: 'room1' } };
const pinned = {
  baseline: '88b86110991b49e6601cec860bb12b0e38fa21d13f5c4db8360b09c4e3ae8d9f',
  checked: '34dfc465098462ae1ac1c5ffdc4c8356bb2520f4be18022ef32cf3f8854ab091',
  calls: 'c2eb4a5823ae029fa9f20737c4edfe97a31a225a701eaf792cc2b428777ff42b',
};

function source(key) {
  const bytes = readFileSync(here('source/' + key + '.csv'));
  assert.equal(createHash('sha256').update(bytes).digest('hex'), pinned[key], 'Use the bundled synthetic inputs only');
  return bytes.toString('ascii').trimEnd().split('\n').slice(1).map(line => line.split(','));
}

function convert([, name, , start, end]) {
  const [event, call] = name.split('/');
  return {
    resourceType: 'Appointment',
    identifier: [{ system, value: event }],
    status: 'booked',
    start: start.replace(' ', 'T') + 'Z',
    end: end.replace(' ', 'T') + 'Z',
    supportingInformation: [{ type: 'Communication', identifier: { system: callSystem, value: call } }],
    participant: [{ actor: room, status: 'accepted' }],
  };
}

const eventId = a => a.identifier[0].value;
const callId = a => a.supportingInformation[0].identifier.value;
const query = (client, params) => client.searchResources('Appointment', params, { cache: 'no-store' });
const lookup = (client, event) => query(client, { identifier: system + '|' + event });
const project = ({ id, meta, ...a }) => a; // Exclude only non-repeatable mock storage fields.
const validate = a => assert.deepEqual(validateResource(a), []);

async function write(client, proposed) {
  validate(proposed);
  const stored = proposed.id
    ? await client.updateResource(structuredClone(proposed))
    : await client.createResource(structuredClone(proposed));
  assert.ok(stored.id);
  if (proposed.id) assert.equal(stored.id, proposed.id);
  const saved = await client.readResource('Appointment', stored.id, { cache: 'no-store' });
  validate(saved);
  assert.deepEqual(project(saved), project(proposed));
  return saved;
}

// One serialized importer. Replayed create messages never authorize a state change.
async function retry(client, incoming) {
  validate(incoming);
  const matches = await lookup(client, eventId(incoming));
  if (matches.length !== 1) return 'review';
  const [saved] = matches;
  if (saved.status === 'cancelled') return 'preserve-cancellation';
  return isDeepStrictEqual(project(saved), incoming) ? 'already-saved' : 'review';
}

async function snapshot(client) {
  const rows = await query(client, {});
  assert.equal(new Set(rows.map(a => a.id)).size, rows.length);
  const booked = await query(client, { status: 'booked' });
  const cancelled = await query(client, { status: 'cancelled' });
  const ids = list => list.map(a => a.id).sort();
  assert.deepEqual(ids([...booked, ...cancelled]), ids(rows));
  for (const a of rows) validate(a);
  return rows.map(project).sort((a,b) => eventId(a).localeCompare(eventId(b)));
}

function score(rows) {
  const active = rows.filter(a => a.status === 'booked');
  const promises = source('calls').filter(([, , start]) => start);
  const matches = promises.filter(([call, , start]) => {
    const sameCall = active.filter(a => callId(a) === call);
    const expected = '2027-01-08T' + start + ':00Z';
    return sameCall.length === 1 && sameCall[0].start === expected &&
      active.filter(a => a.start === expected).length === 1;
  });
  return [rows.length, active.length, rows.length - active.length, new Set(active.map(callId)).size,
    new Set(active.map(a => a.start)).size, matches.length];
}

async function run() {
  for (const file of ['profiles-types', 'profiles-resources']) {
    indexStructureDefinitionBundle(readJson('fhir/r4/' + file + '.json'));
  }
  indexSearchParameterBundle(readJson('fhir/r4/search-parameters.json'));
  const checked = source('checked').map(convert);
  const { status, ...missingStatus } = checked[0];
  assert.throws(() => validateResource(missingStatus), e => e.outcome?.issue.some(i => i.expression?.includes('Appointment.status')));
  const data = {};
  const stats = ['scenario,total,booked,cancelled,distinct_calls_booked,distinct_starts_booked,promises_met_exclusively'];
  function record(label, rows, expected) {
    const counts = score(rows);
    assert.deepEqual(counts, expected, label);
    data[label] = rows;
    stats.push([label, ...counts].join(','));
  }
  for (const name of ['baseline', 'checked', 'blind', 'guarded']) {
    const client = new MockClient();
    const input = name === 'baseline' ? source(name).map(convert) : checked;
    for (const resource of input) await write(client, resource);
    const initial = await snapshot(client);
    assert.deepEqual(initial, input);
    if (name === 'baseline' || name === 'checked') {
      record(name, initial, name === 'baseline' ? [4,4,0,3,3,1] : [4,4,0,4,4,4]);
      continue;
    }
    const stale = checked[1];
    assert.equal(await retry(client, stale), 'already-saved');
    assert.equal(await retry(client, { ...stale, start: checked[2].start, end: checked[2].end }), 'review');
    const current = await lookup(client, 'E005');
    assert.equal(current.length, 1);
    const cancelled = await write(client, {
      ...current[0], status: 'cancelled', participant: [{actor: room, status: 'declined'}],
    });
    const replacement = { ...stale, identifier: [{system, value:'R005'}] };
    await write(client, replacement);
    const prior = await snapshot(client);
    assert.deepEqual(score(prior), [5,4,1,4,4,4]);
    if (name === 'blind') {
      record('replaced', prior, [5,4,1,4,4,4]);
      await write(client, { ...stale, id: cancelled.id });
      record(name, await snapshot(client), [5,5,0,4,4,3]);
    } else {
      assert.deepEqual(prior, data.replaced);
      assert.equal(await retry(client, stale), 'preserve-cancellation');
      const after = await snapshot(client);
      assert.deepEqual(after, prior);
      record(name, after, [5,4,1,4,4,4]);
    }
  }
  const summary = stats.join('\n') + '\n';
  const files = { 'summary.csv': summary, 'appointments.json': JSON.stringify(data, null, 2) + '\n' };
  for (const [name, value] of Object.entries(files)) {
    const path = here('evidence/' + name);
    if (process.argv[2] === '--save') writeFileSync(path, value);
    else assert.equal(readFileSync(path, 'utf8'), value, 'Replay differs from ' + name);
  }
  process.stdout.write(summary);
}

run().catch(error => { console.error(error.message); process.exitCode = 1; });
