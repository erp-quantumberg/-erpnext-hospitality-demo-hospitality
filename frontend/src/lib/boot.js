import { readonly } from 'vue'

export function readBootData() {
  const element = document.getElementById('demo-boot')
  if (!element) {
    return {}
  }
  try {
    return JSON.parse(element.textContent || '{}')
  } catch (error) {
    return {}
  }
}

export function useBootData() {
  return readonly(readBootData())
}
