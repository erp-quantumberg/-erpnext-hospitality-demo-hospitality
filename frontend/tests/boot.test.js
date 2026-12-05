import { describe, it, expect, beforeEach } from 'vitest'
import { readBootData, useBootData } from '../src/lib/boot'

describe('readBootData', () => {
  beforeEach(() => { document.body.innerHTML = '' })
  it('returns {} when no element', () => {
    expect(readBootData()).toEqual({})
  })
  it('parses JSON from #demo-boot', () => {
    document.body.innerHTML = '<script id="demo-boot" type="application/json">{"demo_enabled":true,"csrf_token":"x","tiles":[]}</script>'
    expect(readBootData()).toEqual({ demo_enabled: true, csrf_token: 'x', tiles: [] })
  })
  it('returns {} on invalid JSON', () => {
    document.body.innerHTML = '<script id="demo-boot" type="application/json">not json</script>'
    expect(readBootData()).toEqual({})
  })
  it('useBootData returns readonly (writes ignored)', () => {
    document.body.innerHTML = '<script id="demo-boot" type="application/json">{"a":1}</script>'
    const boot = useBootData()
    expect(boot.a).toBe(1)
    try { boot.a = 999 } catch (e) { /* readonly throws in strict mode */ }
    expect(boot.a).toBe(1)
  })
})
