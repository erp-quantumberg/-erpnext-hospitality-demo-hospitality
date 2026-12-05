export function useScrollToTop() {
  function prefersReducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  }

  function scrollToTop() {
    const behavior = prefersReducedMotion() ? 'auto' : 'smooth'
    if (typeof window.scrollTo === 'function') {
      window.scrollTo({ top: 0, left: 0, behavior })
    }
    const heading = document.getElementById('main-heading')
    if (heading) {
      heading.focus({ preventScroll: true })
    }
  }

  function goToTop(event) {
    if (event) {
      event.preventDefault()
    }
    if (window.location.hash) {
      window.history.replaceState(null, '', window.location.pathname + window.location.search)
    }
    scrollToTop()
  }

  return { goToTop, scrollToTop }
}
