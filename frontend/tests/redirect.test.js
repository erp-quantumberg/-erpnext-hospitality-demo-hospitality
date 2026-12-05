import { describe, it, expect, beforeEach } from 'vitest'
import { validateRedirect, cleanRedirectQuery, resolveRedirectTarget, DEFAULT_REDIRECT } from '../src/lib/redirect'

const HOSTILE = [
  '', null, undefined, 'evil.com', 'https://evil.com', 'http://evil.com', '//evil.com', 'javascript:alert(1)',
  '/\\evil.com', '/kamra-evil', '/qdynamics-hospitalityx', '/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',
  '/qdynamics-hospitality%2F%2Fevil', '/qdynamics-hospitality%5c%5cevil', 'https://evil.com/qdynamics-hospitality',
  '/qdynamics-hospitality%2f%2fevil', '//evil.com/qdynamics-hospitality', '/' + 'x'.repeat(2050), '/kamra%2F%2Fevil',
  'javascript:alert(1)', ' /qdynamics-hospitality',
]

describe('validateRedirect', () => {
  it('falls back for non-strings and empty', () => {
    expect(validateRedirect('')).toBe(DEFAULT_REDIRECT)
    expect(validateRedirect(null)).toBe(DEFAULT_REDIRECT)
    expect(validateRedirect(undefined)).toBe(DEFAULT_REDIRECT)
    expect(validateRedirect(123)).toBe(DEFAULT_REDIRECT)
  })
  it('rejects hostile inputs', () => {
    for (const value of HOSTILE) {
      expect(validateRedirect(value)).toBe(DEFAULT_REDIRECT)
    }
  })
  it('honors a custom fallback', () => {
    expect(validateRedirect('evil', '/kamra')).toBe('/kamra')
  })
  it('keeps valid targets', () => {
    expect(validateRedirect('/qdynamics-hospitality')).toBe('/qdynamics-hospitality')
    expect(validateRedirect('/qdynamics-hospitality/billing')).toBe('/qdynamics-hospitality/billing')
    expect(validateRedirect('/kamra')).toBe('/kamra')
    expect(validateRedirect('/kamra/book')).toBe('/kamra/book')
    expect(validateRedirect('/kamra/checkin')).toBe('/kamra/checkin')
  })
  it('rejects overlong values', () => {
    expect(validateRedirect('/qdynamics-hospitality/' + 'x'.repeat(2050))).toBe(DEFAULT_REDIRECT)
  })
})

describe('cleanRedirectQuery', () => {
  beforeEach(() => { window.history.replaceState({}, '', '/demo-login') })
  it('removes named param, preserving others', () => {
    window.history.replaceState({}, '', '/demo-login?redirect-to=%2F%2Fevil&foo=1')
    cleanRedirectQuery('redirect-to')
    expect(window.location.search).toBe('?foo=1')
  })
  it('clears param entirely', () => {
    window.history.replaceState({}, '', '/demo-login?redirect-to=x')
    cleanRedirectQuery('redirect-to')
    expect(window.location.search).toBe('')
  })
})

describe('resolveRedirectTarget', () => {
  beforeEach(() => { window.history.replaceState({}, '', '/demo-login') })
  it('uses boot fallback', () => {
    expect(resolveRedirectTarget({ redirect_target: '/kamra' })).toBe('/kamra')
    expect(resolveRedirectTarget({})).toBe(DEFAULT_REDIRECT)
  })
  it('validates redirect-to and strips invalid', () => {
    window.history.replaceState({}, '', '/demo-login?redirect-to=' + encodeURIComponent('//evil.com'))
    expect(resolveRedirectTarget({ redirect_target: '/kamra' })).toBe('/kamra')
    expect(window.location.search).not.toContain('redirect-to')
  })
  it('keeps valid redirect-to', () => {
    window.history.replaceState({}, '', '/demo-login?redirect-to=' + encodeURIComponent('/qdynamics-hospitality/billing'))
    expect(resolveRedirectTarget({ redirect_target: '/kamra' })).toBe('/qdynamics-hospitality/billing')
  })
  it('strips redirect_to alias', () => {
    window.history.replaceState({}, '', '/demo-login?redirect_to=%2Fkamra%2Fbook')
    expect(resolveRedirectTarget({ redirect_target: '/qdynamics-hospitality' })).toBe('/qdynamics-hospitality')
    expect(window.location.search).not.toContain('redirect_to')
  })
})
