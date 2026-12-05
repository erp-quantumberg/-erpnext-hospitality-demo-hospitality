import { describe, it, expect, beforeEach, vi } from 'vitest'
import { useScrollToTop } from '../src/lib/scroll'

describe('useScrollToTop', () => {
  beforeEach(() => {
    document.body.innerHTML = '<h1 id="main-heading" tabindex="-1">x</h1>'
    window.history.replaceState({}, '', '/')
    vi.restoreAllMocks()
  })
  it('scrolls to top and focuses main heading', () => {
    const scrollTo = vi.fn()
    vi.stubGlobal('scrollTo', scrollTo)
    const focus = vi.spyOn(document.getElementById('main-heading'), 'focus').mockImplementation(() => {})
    const { scrollToTop } = useScrollToTop()
    scrollToTop()
    expect(scrollTo).toHaveBeenCalledWith(expect.objectContaining({ top: 0, left: 0 }))
    expect(focus).toHaveBeenCalled()
  })
  it('goToTop clears hash + prevents default + reduced-motion auto', () => {
    window.history.replaceState({}, '', '/#features')
    const scrollTo = vi.fn()
    vi.stubGlobal('scrollTo', scrollTo)
    vi.stubGlobal('matchMedia', vi.fn().mockReturnValue({ matches: true }))
    const { goToTop } = useScrollToTop()
    const preventDefault = vi.fn()
    goToTop({ preventDefault })
    expect(preventDefault).toHaveBeenCalled()
    expect(window.location.hash).toBe('')
    expect(scrollTo).toHaveBeenCalledWith(expect.objectContaining({ behavior: 'auto' }))
  })
})
