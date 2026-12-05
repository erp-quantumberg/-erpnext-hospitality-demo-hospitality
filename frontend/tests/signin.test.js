import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { postForm, useSignIn } from '../src/lib/signin'

describe('postForm', () => {
  beforeEach(() => { vi.restoreAllMocks() })
  it('POSTs FormData with CSRF header + field, same-origin', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ message: 'ok' }) })
    vi.stubGlobal('fetch', fetchMock)
    const res = await postForm('/api/method/login', { usr: 'a@b.c', pwd: 'x' }, 'TOKEN')
    expect(res.ok).toBe(true)
    expect(res.data).toEqual({ message: 'ok' })
    const [url, opts] = fetchMock.mock.calls[0]
    expect(url).toBe('/api/method/login')
    expect(opts.method).toBe('POST')
    expect(opts.credentials).toBe('same-origin')
    expect(opts.headers['X-Frappe-CSRF-Token']).toBe('TOKEN')
    const body = opts.body
    expect(body.get('usr')).toBe('a@b.c')
    expect(body.get('pwd')).toBe('x')
    expect(body.get('csrf_token')).toBe('TOKEN')
  })
  it('handles non-JSON responses', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, json: async () => { throw new Error('x') } }))
    const res = await postForm('/x', {}, '')
    expect(res.ok).toBe(false)
    expect(res.data).toEqual({})
  })
})

describe('useSignIn', () => {
  beforeEach(() => { vi.restoreAllMocks() })
  afterEach(() => { vi.unstubAllGlobals() })
  it('signInTyped uses /api/method/login then location.replace', async () => {
    const replace = vi.fn()
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => ({ message: 'Logged In' }) }))
    vi.stubGlobal('location', { replace })
    const { signInTyped } = useSignIn({ csrf_token: 'T' }, '/qdynamics-hospitality/billing')
    const ok = await signInTyped('a@b.c', 'pw')
    expect(ok).toBe(true)
    expect(replace).toHaveBeenCalledWith('/qdynamics-hospitality/billing')
  })
  it('signInTyped returns false on failure', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, json: async () => ({}) }))
    const { signInTyped } = useSignIn({}, '/qdynamics-hospitality')
    expect(await signInTyped('a@b.c', 'bad')).toBe(false)
  })
  it('signInRole posts role_id to demo_login + replaces', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ message: { redirect_to: '/x' } }) })
    vi.stubGlobal('fetch', fetchMock)
    const replace = vi.fn()
    vi.stubGlobal('location', { replace })
    const { signInRole } = useSignIn({ csrf_token: 'T' }, '/qdynamics-hospitality')
    expect(await signInRole('front-desk')).toBe(true)
    const [url, opts] = fetchMock.mock.calls[0]
    expect(url).toBe('/api/method/demo_hospitality.accounts_api.demo_login')
    expect(opts.body.get('role_id')).toBe('front-desk')
    expect(replace).toHaveBeenCalledWith('/qdynamics-hospitality')
  })
})
