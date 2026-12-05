export async function postForm(url, fields, csrfToken) {
  const formData = new FormData()
  Object.keys(fields).forEach((key) => {
    formData.append(key, fields[key])
  })
  if (csrfToken) {
    formData.append('csrf_token', csrfToken)
  }
  const response = await fetch(url, {
    method: 'POST',
    headers: csrfToken ? { 'X-Frappe-CSRF-Token': csrfToken } : {},
    body: formData,
    credentials: 'same-origin',
  })
  const data = await response.json().catch(() => ({}))
  return { ok: response.ok, data }
}

export function useSignIn(boot, redirectTarget) {
  const csrfToken = boot && boot.csrf_token ? boot.csrf_token : ''

  async function signInTyped(email, password) {
    const result = await postForm('/api/method/login', { usr: email, pwd: password }, csrfToken)
    if (result.ok && result.data && result.data.message) {
      window.location.replace(redirectTarget)
      return true
    }
    return false
  }

  async function signInRole(roleId) {
    const result = await postForm(
      '/api/method/demo_hospitality.accounts_api.demo_login',
      { role_id: roleId },
      csrfToken
    )
    if (result.data && result.data.message && result.data.message.redirect_to) {
      window.location.replace(redirectTarget)
      return true
    }
    return false
  }

  return { signInTyped, signInRole }
}
