export const DEFAULT_REDIRECT = '/qdynamics-hospitality'

const MAX_REDIRECT_LENGTH = 2048

function decode(value) {
  try {
    return decodeURIComponent(value)
  } catch (error) {
    return null
  }
}

export function validateRedirect(value, fallback = DEFAULT_REDIRECT) {
  if (typeof value !== 'string' || value.length === 0) {
    return fallback
  }
  if (value.length > MAX_REDIRECT_LENGTH) {
    return fallback
  }
  const lowerValue = value.toLowerCase()
  if (lowerValue.indexOf('%2f') !== -1 || lowerValue.indexOf('%5c') !== -1) {
    return fallback
  }
  if (value.indexOf('//') === 0 || value.indexOf('\\') !== -1) {
    return fallback
  }
  if (value.indexOf('/') !== 0) {
    return fallback
  }
  const decoded = decode(value)
  if (decoded === null) {
    return fallback
  }
  if (decoded.indexOf('\\') !== -1 || decoded.indexOf('//') === 0) {
    return fallback
  }
  const lower = decoded.toLowerCase()
  if (lower.indexOf('https:') === 0 || lower.indexOf('http:') === 0 || lower.indexOf('javascript:') === 0) {
    return fallback
  }
  if (
    decoded === '/qdynamics-hospitality' ||
    decoded.indexOf('/qdynamics-hospitality/') === 0 ||
    decoded === '/kamra' ||
    decoded.indexOf('/kamra/') === 0
  ) {
    return value
  }
  return fallback
}

export function cleanRedirectQuery(name) {
  const params = new URLSearchParams(window.location.search)
  params.delete(name)
  const search = params.toString()
  const url = window.location.pathname + (search ? '?' + search : '')
  window.history.replaceState({}, '', url)
}

export function resolveRedirectTarget(boot) {
  const fallback = boot && boot.redirect_target ? boot.redirect_target : DEFAULT_REDIRECT
  const params = new URLSearchParams(window.location.search)
  const initial = params.get('redirect-to')
  if (initial) {
    const validated = validateRedirect(initial, fallback)
    if (validated !== initial) {
      cleanRedirectQuery('redirect-to')
    }
    return validated
  }
  if (params.has('redirect_to')) {
    cleanRedirectQuery('redirect_to')
  }
  return fallback
}
