import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { csv, replay } from './replay.mjs'

const runs = replay()
const notices = run => run.rows.slice(1).flatMap(row => row.accepted)
const forC = row => row.attempts.includes('new-C12')

test('all 36 scenarios reproduce the 144 recorded polls', () => {
  const recorded = readFileSync(new URL('./observations.csv', import.meta.url), 'utf8')
  assert.equal(csv(runs), recorded.replaceAll('\r\n', '\n'))
  assert.equal(runs.length, 36)
  const cases = new Set()
  for (const { order, fault, laterC, rows } of runs) {
    assert.equal([...order].sort().join(''), 'ABC')
    assert.ok(['none', 'reject', 'write'].includes(fault))
    assert.ok(['present', 'absent'].includes(laterC))
    cases.add([order, fault, laterC].join('/'))
    assert.deepEqual(rows.map(r => r.minute), [0, 5, 10, 15])
    assert.deepEqual(rows[0].accepted, ['new-B10'])
    assert.equal(rows[1].events.map(slot => slot[0]).join(''), order)
    assert.deepEqual(rows[2].events, rows[1].events.filter(s => laterC === 'present' || s !== 'C12'))
    assert.deepEqual(rows[3].events, rows[2].events)
  }
  assert.equal(cases.size, 36)
})

test('12 clean runs accept each change once, with no retry', () => {
  const clean = runs.filter(r => r.fault === 'none')
  assert.equal(clean.length, 12)
  for (const { rows } of clean) {
    assert.deepEqual(rows[1].accepted.toSorted(), ['move-B11', 'new-A09', 'new-C12'])
    assert.deepEqual(rows[2].attempts, [])
  }
})

test('a rejection and a failed save leave the same old time but different mail histories', () => {
  for (const run of runs.filter(r => r.fault !== 'none')) {
    const [, failed, retry] = run.rows
    assert.equal(failed.attempts.at(-1), 'move-B11')
    assert.ok(failed.saved.includes('B10'))
    assert.ok(!failed.saved.includes('B11'))
    assert.equal(failed.accepted.includes('move-B11'), run.fault === 'write')
    assert.ok(retry.accepted.includes('move-B11'))
    assert.ok(retry.saved.includes('B11'))
    const sent = notices(run)
    assert.equal(sent.filter(x => x === 'move-B11').length, run.fault === 'write' ? 2 : 1)
    assert.equal(sent.filter(x => x === 'new-A09').length, 1)
  }
})

test('C gets 24 immediate attempts, 6 delayed attempts and 6 runs with no attempt', () => {
  const counts = { immediate: 0, delayed: 0, missing: 0 }
  for (const { order, fault, laterC, rows } of runs) {
    const blocked = fault !== 'none' && order.indexOf('B') < order.indexOf('C')
    const when = rows.filter(forC).map(r => r.minute)
    assert.deepEqual(when, !blocked ? [5] : laterC === 'present' ? [10] : [])
    counts[when.length === 0 ? 'missing' : when[0] === 5 ? 'immediate' : 'delayed']++
  }
  assert.deepEqual(counts, { immediate: 24, delayed: 6, missing: 6 })
})

test('three runs match the clean total with one duplicated move and no C alert', () => {
  const misleading = runs.filter(r => notices(r).length === 3 && new Set(notices(r)).size < 3)
  assert.deepEqual(misleading.map(r => r.order), ['ABC', 'BAC', 'BCA'])
  for (const run of misleading) {
    assert.equal(run.fault, 'write')
    assert.equal(run.laterC, 'absent')
    assert.deepEqual(notices(run).sort(), ['move-B11', 'move-B11', 'new-A09'])
    assert.ok(!run.rows.some(forC))
  }
})

test('the final unchanged poll makes no attempt in any run', () => {
  for (const { rows } of runs) {
    assert.deepEqual(rows[3].attempts, [])
    assert.deepEqual(rows[3].saved, rows[2].saved)
  }
})
