// Each slot gives the booking label and its start hour in UTC on the same day.
export function* scenarios() {
  const slots = { A: 'A09', B: 'B11', C: 'C12' }
  for (const order of ['ABC', 'ACB', 'BAC', 'BCA', 'CAB', 'CBA']) {
    const batch = [...order].map(label => slots[label])
    for (const fault of ['none', 'reject', 'write']) {
      for (const laterC of ['present', 'absent']) {
        const later = batch.filter(slot => laterC === 'present' || slot !== 'C12')
        yield { order, fault, laterC, polls: [
          { minute: 0, events: ['B10'], inject: 'none' },
          { minute: 5, events: batch, inject: fault },
          { minute: 10, events: later, inject: 'none' },
          { minute: 15, events: later, inject: 'none' }
        ] }
      }
    }
  }
}

// Only the last successfully saved time for each booking survives a poll.
export function model() {
  const saved = new Map()
  return ({ events, inject }) => {
    const attempts = []
    const accepted = []
    let outcome = 'ok'
    for (const slot of events) {
      const label = slot[0]
      if (saved.get(label) === slot) continue
      const notice = (saved.has(label) ? 'move-' : 'new-') + slot
      attempts.push(notice)
      if (slot === 'B11' && inject === 'reject') {
        outcome = 'rejected'
        break
      }
      accepted.push(notice)
      if (slot === 'B11' && inject === 'write') {
        outcome = 'unsaved'
        break
      }
      saved.set(label, slot)
    }
    return { attempts, accepted, saved: [...saved.values()].sort(), outcome }
  }
}

export function replay(makePoll = model) {
  return Array.from(scenarios(), scenario => {
    const poll = makePoll()
    const rows = scenario.polls.map(input => ({ ...input, ...poll(input) }))
    return { ...scenario, rows }
  })
}

// The fixed vocabulary contains no commas, quotes or line breaks.
export function csv(runs) {
  const lines = ['order,fault_at_minute_5,C_after_minute_5,minute,events,attempts,accepted,saved,outcome']
  for (const { order, fault, laterC, rows } of runs) {
    for (const row of rows) {
      const lists = [row.events, row.attempts, row.accepted, row.saved]
      lines.push([order, fault, laterC, row.minute, ...lists.map(xs => xs.join(' ')), row.outcome].join(','))
    }
  }
  return lines.join('\n') + '\n'
}
